"""Combined search + profile scraper runner for TradeHolding.net (agri domain)."""

from __future__ import annotations

import json
import logging
import random
import signal
import sys
import time
from pathlib import Path
from typing import Any

from src.config_loader import (
    db_path,
    load_scraped_company_ids_from_suffixes,
    load_settings,
    log_dir,
    output_dir,
)
from src.filters import SearchCombo, iter_combos
from src.geo import CountryInfo, get_country
from src.parsers.products_parser import parse_products_next_page, parse_company_products_detailed
from src.parsers.profile_parser import parse_profile
from src.parsers.search_parser import (
    parse_has_next_page,
    parse_result_count,
    parse_search_results,
)
from src.session import BrowserSession
from src.storage.country_db import CountryDB, export_country_csv, export_profile_csv
from src.terms_loader import load_keywords
from src.tradeholding_urls import (
    build_company_products_url,
    build_profile_url,
    build_search_url,
)

logger = logging.getLogger(__name__)

_stop_requested = False


def _request_delay(settings: dict[str, Any], *, empty: bool = False) -> float:
    if empty:
        lo = float(settings.get("request_delay_empty_min_seconds", 0.4))
        hi = float(settings.get("request_delay_empty_max_seconds", 1.5))
    else:
        lo = float(settings.get("request_delay_min_seconds", 1.0))
        hi = float(settings.get("request_delay_max_seconds", 5.0))
    if hi < lo:
        lo, hi = hi, lo
    return random.uniform(lo, hi)


def _sleep_request_delay(settings: dict[str, Any], *, empty: bool = False) -> float:
    seconds = _request_delay(settings, empty=empty)
    time.sleep(seconds)
    return seconds


def _merge_product_lists(*parts: str) -> str:
    items: list[str] = []
    seen: set[str] = set()
    for part in parts:
        for item in part.split(";"):
            cleaned = item.strip()
            key = cleaned.lower()
            if cleaned and key not in seen:
                seen.add(key)
                items.append(cleaned)
    return "; ".join(items)


def _scrape_company_products(
    session: BrowserSession,
    company_id: str,
    settings: dict[str, Any],
) -> list[dict[str, Any]]:
    global _stop_requested
    max_pages = int(settings.get("max_product_pages", 10))
    results_per_page = int(settings.get("results_per_page", 20))
    all_products: list[dict[str, Any]] = []
    seen: set[str] = set()
    page_offset = 0
    pages_fetched = 0

    while pages_fetched < max_pages and not _stop_requested:
        url = build_company_products_url(company_id, page_offset)
        html = session.fetch_html(url)
        pages_fetched += 1
        items = parse_company_products_detailed(html)
        if not items:
            break
        for item in items:
            key = item["name"].lower()
            if key not in seen:
                seen.add(key)
                all_products.append(item)

        next_offset = parse_products_next_page(html, page_offset, results_per_page)
        if next_offset is None or next_offset <= page_offset:
            break
        page_offset = next_offset
        _sleep_request_delay(settings)

    return all_products


def _enrich_profile_products(
    session: BrowserSession,
    profile: dict[str, Any],
    settings: dict[str, Any],
) -> dict[str, Any]:
    if int(profile.get("products_count") or 0) <= 0:
        return profile

    company_id = profile["company_id"]
    try:
        showroom_products = _scrape_company_products(session, company_id, settings)
        if showroom_products:
            profile["product_list"] = _merge_product_lists(
                profile.get("product_list") or "",
                "; ".join(p["name"] for p in showroom_products),
            )
            profile["product_list_detailed"] = json.dumps(showroom_products, ensure_ascii=False)
            logger.info(
                "  Products scraped: %d item(s) for %s",
                len(showroom_products),
                company_id,
            )
    except Exception as exc:
        logger.warning("  Product showroom failed for %s: %s", company_id, exc)
    return profile


def _tag_growiqx_fields(profile: dict[str, Any], combo: SearchCombo, settings: dict[str, Any]) -> dict[str, Any]:
    """Attach search_term/category/source fields."""
    profile["search_term"] = combo.search_term
    profile["category"] = combo.category
    profile["source_platform"] = settings.get("source_platform", "TradeHolding")
    profile["source_url"] = profile.get("profile_url")
    profile["evidence_level"] = settings.get("evidence_level", "confirmed")
    return profile


def _handle_sigint(signum, frame) -> None:
    global _stop_requested
    _stop_requested = True
    logger.warning("Stop requested (Ctrl+C). Finishing current step then exporting...")


def _setup_logging(log_file: Path) -> None:
    log_file.parent.mkdir(parents=True, exist_ok=True)
    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    root.handlers.clear()
    sh = logging.StreamHandler(sys.stdout)
    sh.setFormatter(fmt)
    root.addHandler(sh)
    fh = logging.FileHandler(log_file, encoding="utf-8")
    fh.setFormatter(fmt)
    root.addHandler(fh)


def run_search(
    country_name: str,
    *,
    entity_group: str | None = None,
    search_term_limit: int | None = None,
    max_combos: int | None = None,
    priority: int | None = None,
    force_rerun: bool = False,
    show_browser: bool = False,
) -> None:
    global _stop_requested
    _stop_requested = False
    signal.signal(signal.SIGINT, _handle_sigint)

    settings = load_settings()
    country = get_country(country_name)
    base_suffix = settings["discovery_db_suffix"]

    # Priority-2 runs write into their own data/output/logs folders (data/priority2/...)
    # with their own DB suffix, and automatically skip any company already scraped
    # under the base (priority-1) suffix in the original data/ folder — see
    # skip_profiles_scraped_in_suffixes below.
    if priority == 2:
        suffix = f"{base_suffix}_p2"
        data_root, output_root, logs_root = "data/priority2", "output/priority2", "logs/priority2"
    else:
        suffix = base_suffix
        data_root, output_root, logs_root = "data", "output", "logs"

    prefix = f"{country.slug}_{suffix}"

    log_path = log_dir(country.continent, root=logs_root) / f"{prefix}_progress.log"
    _setup_logging(log_path)

    keywords = load_keywords(
        entity_group=entity_group,
        search_term_limit=search_term_limit,
        priority=priority,
    )
    combos = iter_combos(country, keywords, max_combos=max_combos)
    logger.info(
        "Starting TradeHolding scrape: %s (%d keyword combos)",
        country.name,
        len(combos),
    )

    db_file = db_path(country.continent, country.slug, suffix, root=data_root)
    db = CountryDB(db_file)
    db.init_run_meta(country.name, country.continent)

    prior_suffixes = list(settings.get("skip_profiles_scraped_in_suffixes") or [])
    if priority == 2 and base_suffix not in prior_suffixes:
        prior_suffixes = [*prior_suffixes, base_suffix]
    already_scraped = load_scraped_company_ids_from_suffixes(
        country.continent,
        country.slug,
        prior_suffixes,
        exclude_suffix=suffix,
    )
    if already_scraped:
        logger.info(
            "Will skip profile scrape for %d companies already scraped in: %s",
            len(already_scraped),
            ", ".join(prior_suffixes),
        )

    out = output_dir(country.continent, root=output_root)
    search_condition = int(settings.get("search_term_condition", 2))
    max_pages = int(settings.get("max_search_pages", 10))
    max_per_combo = int(settings.get("max_companies_per_combo", 100))
    results_per_page = int(settings.get("results_per_page", 20))
    try:
        with BrowserSession(
            country.slug,
            headless=not show_browser,
            interactive_warmup=show_browser,
        ) as session:
            for i, combo in enumerate(combos, 1):
                if _stop_requested:
                    break
                if db.combo_should_skip(combo.combo_id, force_rerun):
                    logger.info(
                        "[%d/%d] Skip (done): %s / %s",
                        i, len(combos), combo.entity_group, combo.search_term,
                    )
                    continue

                logger.info(
                    "[%d/%d] Search: %s / %s (priority=%s)",
                    i, len(combos), combo.entity_group, combo.search_term, combo.priority,
                )
                db.mark_combo_in_progress(
                    {
                        "combo_id": combo.combo_id,
                        "location_triple": combo.location_triple,
                        "entity_group": combo.entity_group,
                        "search_term": combo.search_term,
                        "category": combo.category,
                        "priority": combo.priority,
                    }
                )

                try:
                    total_found, pages = _scrape_combo(
                        session=session,
                        db=db,
                        combo=combo,
                        search_condition=search_condition,
                        max_pages=max_pages,
                        max_per_combo=max_per_combo,
                        results_per_page=results_per_page,
                        settings=settings,
                        already_scraped=already_scraped,
                    )
                    db.mark_combo_done(
                        combo.combo_id,
                        result_count=total_found,
                        pages_fetched=pages,
                        empty=total_found == 0,
                    )
                    db.commit()
                    db.touch_run_meta()
                    waited = _sleep_request_delay(settings, empty=total_found == 0)
                    logger.debug("Paused %.1fs before next combo", waited)
                except Exception as exc:
                    logger.error("Combo failed: %s", exc)
                    db.mark_combo_failed(combo.combo_id, str(exc))
                    db.commit()
                    _sleep_request_delay(settings)

    finally:
        logger.info("Exporting CSV files...")
        export_country_csv(db, out, prefix)
        export_profile_csv(db, out, prefix)
        summary = db.progress_summary()
        logger.info("Progress: %s", summary)
        db.close()

    if _stop_requested:
        logger.info("Run stopped by user. Progress saved; re-run to resume.")
    else:
        logger.info("Run complete.")


def _scrape_combo(
    session: BrowserSession,
    db: CountryDB,
    combo: SearchCombo,
    search_condition: int,
    max_pages: int,
    max_per_combo: int,
    results_per_page: int,
    settings: dict[str, Any],
    already_scraped: set[str] | None = None,
) -> tuple[int, int]:
    global _stop_requested
    page_offset = 0
    pages_fetched = 0
    companies_seen = 0
    total_reported = 0
    prior_scraped = already_scraped or set()

    while pages_fetched < max_pages and companies_seen < max_per_combo:
        if _stop_requested:
            break

        url = build_search_url(
            combo.country,
            combo.search_term,
            search_term_condition=search_condition,
            page_offset=page_offset,
        )
        html = session.fetch_html(url)
        pages_fetched += 1

        if pages_fetched == 1:
            total_reported = parse_result_count(html)

        hits = parse_search_results(html)
        if not hits:
            break

        for hit in hits:
            if companies_seen >= max_per_combo:
                break
            companies_seen += 1
            cid = hit["company_id"]
            db.upsert_company_unique(cid, hit["company_name"], hit["profile_url"])
            db.insert_search_result(
                {
                    "combo_id": combo.combo_id,
                    "company_id": cid,
                    "company_name": hit["company_name"],
                    "profile_url": hit["profile_url"],
                    "location": hit.get("location"),
                    "snippet": hit.get("snippet"),
                    "logo_url": hit.get("logo_url"),
                    "entity_group": combo.entity_group,
                    "search_term": combo.search_term,
                    "category": combo.category,
                    "raw": hit,
                }
            )

            if not db.needs_profile_scrape(cid):
                continue

            if cid in prior_scraped:
                db.mark_profile_skipped_existing(cid)
                logger.info(
                    "  Profile skip (already scraped earlier): %s (%s)",
                    hit["company_name"],
                    cid,
                )
                continue

            profile_url = hit["profile_url"] or build_profile_url(cid)
            try:
                profile_html = session.fetch_html(profile_url)
                profile = parse_profile(profile_html, cid, profile_url)
                if not profile.get("company_name"):
                    profile["company_name"] = hit["company_name"]
                profile = _enrich_profile_products(session, profile, settings)
                profile = _tag_growiqx_fields(profile, combo, settings)
                db.save_profile(profile, profile_html)
                logger.info("  Profile scraped: %s (%s)", profile["company_name"], cid)
                _sleep_request_delay(settings)
            except Exception as exc:
                db.mark_profile_failed(cid, str(exc))
                logger.warning("  Profile failed for %s: %s", cid, exc)

        db.commit()

        next_offset = parse_has_next_page(html, page_offset, results_per_page)
        if next_offset is None or next_offset <= page_offset:
            break
        page_offset = next_offset
        _sleep_request_delay(settings)

    result_count = total_reported if total_reported else companies_seen
    logger.info(
        "  Found %d companies on %d page(s) (scraped %d cards)",
        result_count, pages_fetched, companies_seen,
    )
    return result_count, pages_fetched


def reparse_profiles(
    country_name: str,
    *,
    fetch_products: bool = False,
    show_browser: bool = False,
) -> None:
    """Re-parse saved profile HTML (fixes description/fields without re-searching)."""
    settings = load_settings()
    country = get_country(country_name)
    suffix = settings["discovery_db_suffix"]
    prefix = f"{country.slug}_{suffix}"
    log_path = log_dir(country.continent) / f"{prefix}_reparse.log"
    _setup_logging(log_path)

    db_file = db_path(country.continent, country.slug, suffix)
    if not db_file.exists():
        logger.error("No database found for %s: %s", country.name, db_file)
        return

    db = CountryDB(db_file)
    rows = db.conn.execute(
        """
        SELECT r.company_id, r.raw_html,
               COALESCE(p.profile_url, c.profile_url) AS profile_url,
               COALESCE(p.company_name, c.company_name) AS company_name,
               p.category AS category
        FROM company_profile_raw r
        LEFT JOIN company_profiles p ON p.company_id = r.company_id
        LEFT JOIN companies_unique c ON c.company_id = r.company_id
        """
    ).fetchall()

    logger.info("Re-parsing %d saved profiles for %s", len(rows), country.name)
    out = output_dir(country.continent)

    try:
        if fetch_products:
            with BrowserSession(
                country.slug,
                headless=not show_browser,
                interactive_warmup=show_browser,
            ) as session:
                for row in rows:
                    profile = _reparse_one_profile(
                        row, settings=settings, session=session, fetch_products=True,
                    )
                    if profile:
                        db.save_profile(profile, row["raw_html"])
        else:
            for row in rows:
                profile = _reparse_one_profile(row, settings=settings)
                if profile:
                    db.save_profile(profile, row["raw_html"])
        db.commit()
    finally:
        export_country_csv(db, out, prefix)
        export_profile_csv(db, out, prefix)
        db.close()
        logger.info("Re-parse complete. CSV files updated.")


def _reparse_one_profile(
    row: Any,
    *,
    settings: dict[str, Any],
    session: BrowserSession | None = None,
    fetch_products: bool = False,
) -> dict[str, Any] | None:
    cid = row["company_id"]
    raw_html = row["raw_html"]
    if not raw_html:
        return None
    profile_url = row["profile_url"] or build_profile_url(cid)
    profile = parse_profile(raw_html, cid, profile_url)
    if not profile.get("company_name"):
        profile["company_name"] = row["company_name"] or ""
    profile["search_term"] = row.get("search_term") or ""
    profile["category"] = row.get("category") or ""
    profile["source_platform"] = settings.get("source_platform", "TradeHolding")
    profile["source_url"] = profile.get("profile_url")
    profile["evidence_level"] = settings.get("evidence_level", "confirmed")
    if fetch_products and session is not None:
        profile = _enrich_profile_products(session, profile, settings)
    logger.info(
        "  Re-parsed: %s (%s) desc=%d chars products=%d",
        profile.get("company_name") or cid,
        cid,
        len(profile.get("description") or ""),
        len((profile.get("product_list") or "").split(";")) if profile.get("product_list") else 0,
    )
    return profile


def show_progress(country_name: str, *, priority: int | None = None) -> None:
    settings = load_settings()
    country = get_country(country_name)
    base_suffix = settings["discovery_db_suffix"]
    if priority == 2:
        suffix, data_root = f"{base_suffix}_p2", "data/priority2"
    else:
        suffix, data_root = base_suffix, "data"
    db_file = db_path(country.continent, country.slug, suffix, root=data_root)
    if not db_file.exists():
        print(f"No database found for {country.name}: {db_file}")
        return
    db = CountryDB(db_file)
    summary = db.progress_summary()
    print(f"\n=== Progress: {country.name} ===")
    print(f"Database: {db_file}")
    for status, count in sorted(summary["combo_stats"].items()):
        print(f"  Combos {status}: {count}")
    print(f"  Total combos tracked: {summary['total_combos']}")
    print(f"  Unique companies: {summary['unique_companies']}")
    print(f"  Profiles scraped: {summary['profiles_scraped']}")
    print(f"  Search hits: {summary['search_hits']}")
    db.close()
