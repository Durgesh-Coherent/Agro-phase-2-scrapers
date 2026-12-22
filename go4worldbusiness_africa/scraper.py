"""Orchestrates keyword search -> unique company discovery -> profile scrape."""

from __future__ import annotations

import csv
import json
import logging
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import config
import entities
import parser
from http_client import FetchError, get_thread_client
from keywords import Keyword, load_keywords

logger = logging.getLogger(__name__)


class CountryState:
    """Resumable state for one country: scraped companies + keyword progress.

    known_ids: member_ids considered already-scraped (e.g. from a prior main
    run) that should be skipped on discovery but are NOT stored in this
    instance's own companies dict/output CSV — used to keep a fresh run's
    output limited to genuinely new companies.
    """

    def __init__(
        self,
        country: str,
        *,
        progress_path: Path | None = None,
        csv_path: Path | None = None,
        known_ids: set[str] | None = None,
    ) -> None:
        self.country = country
        self.path = progress_path or (config.PROGRESS_DIR / f"{country}.json")
        self.csv_path = csv_path or (config.OUTPUT_DIR / f"{country}.csv")
        self.companies: dict[str, dict] = {}
        self.completed_keywords: set[str] = set()
        self.zero_result_keywords: set[str] = set()
        self._known_ids: set[str] = known_ids or set()
        self._lock = threading.Lock()
        self._load()

    def _load(self) -> None:
        if self.path.exists():
            data = json.loads(self.path.read_text(encoding="utf-8"))
            self.companies = data.get("companies", {})
            self.completed_keywords = set(data.get("completed_keywords", []))
            self.zero_result_keywords = set(data.get("zero_result_keywords", []))
            logger.info(
                "Resumed %s: %s companies, %s keywords done, %s zero-result",
                self.country,
                len(self.companies),
                len(self.completed_keywords),
                len(self.zero_result_keywords),
            )

    def save(self) -> None:
        with self._lock:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            payload = {
                "companies": self.companies,
                "completed_keywords": sorted(self.completed_keywords),
                "zero_result_keywords": sorted(self.zero_result_keywords),
            }
            self.path.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
            self._write_csv()

    def _write_csv(self) -> None:
        self.csv_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=config.CSV_COLUMNS, extrasaction="ignore")
            writer.writeheader()
            for member_id, row in sorted(self.companies.items()):
                out = dict(row)
                out["member_id"] = member_id
                out["products"] = ", ".join(row.get("products", []))
                kw_list = sorted(row.get("keywords", []))
                out["keywords"] = ", ".join(kw_list)
                ent_list, group_list = entities.entities_and_groups(kw_list)
                out["entity"] = "; ".join(ent_list)
                out["main_group"] = "; ".join(group_list)
                writer.writerow(out)

    def has_company(self, member_id: str) -> bool:
        with self._lock:
            return member_id in self.companies or member_id in self._known_ids

    def add_keyword_to_company(self, member_id: str, keyword: str) -> None:
        with self._lock:
            row = self.companies.get(member_id)
            if row is None:
                return
            kws = set(row.get("keywords", []))
            kws.add(keyword)
            row["keywords"] = list(kws)

    def add_company(self, member_id: str, row: dict, keyword: str) -> None:
        with self._lock:
            row = dict(row)
            row["keywords"] = [keyword]
            self.companies[member_id] = row

    def mark_keyword_done(self, keyword: str, zero_result: bool) -> None:
        with self._lock:
            self.completed_keywords.add(keyword)
            if zero_result:
                self.zero_result_keywords.add(keyword)


class Stats:
    """Live run counters, printed to the terminal as a status line."""

    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.pages_fetched = 0
        self.companies_scraped_this_keyword = 0
        self.start_time = time.time()

    def reset_keyword(self) -> None:
        with self.lock:
            self.companies_scraped_this_keyword = 0

    def bump_pages(self, n: int = 1) -> None:
        with self.lock:
            self.pages_fetched += n

    def bump_company(self) -> None:
        with self.lock:
            self.companies_scraped_this_keyword += 1


class Go4WorldScraper:
    def __init__(
        self,
        country: str,
        workers: int = config.DEFAULT_WORKERS,
        *,
        keywords_file: Path | None = None,
        output_label: str | None = None,
        skip_known: bool = True,
    ) -> None:
        self.country = country
        self.country_slug = config.COUNTRY_SLUGS[country]
        self.workers = workers
        self.keywords_file = keywords_file or config.KEYWORDS_FILE

        if output_label:
            known_ids: set[str] = set()
            if skip_known:
                main_progress_path = config.PROGRESS_DIR / f"{country}.json"
                if main_progress_path.exists():
                    main_data = json.loads(main_progress_path.read_text(encoding="utf-8"))
                    known_ids = set(main_data.get("companies", {}).keys())
            self.state = CountryState(
                country,
                progress_path=config.PROGRESS_DIR / f"{country}_{output_label}.json",
                csv_path=config.OUTPUT_DIR / f"{country}_{output_label}.csv",
                known_ids=known_ids,
            )
            logger.info(
                "%s (%s): skip_known=%s, %s already-known companies excluded",
                country,
                output_label,
                skip_known,
                len(known_ids),
            )
        else:
            self.state = CountryState(country)

        self.stats = Stats()

    def run(self, max_keywords: int | None = None) -> None:
        keywords = load_keywords(self.keywords_file)
        if max_keywords:
            keywords = keywords[:max_keywords]

        pending = [
            kw for kw in keywords if kw.text not in self.state.completed_keywords
        ]
        logger.info(
            "%s: %s/%s keywords remaining", self.country, len(pending), len(keywords)
        )

        consecutive_failures = 0

        with ThreadPoolExecutor(max_workers=self.workers) as pool:
            i = 0
            while i < len(pending):
                kw = pending[i]
                self.stats.reset_keyword()
                elapsed = time.time() - self.stats.start_time
                print(
                    f"\n[{self.country}] ({i + 1}/{len(pending)}) keyword: {kw.text!r} "
                    f"| total companies: {len(self.state.companies)} "
                    f"| pages fetched: {self.stats.pages_fetched} "
                    f"| elapsed: {elapsed/60:.1f} min",
                    file=sys.stdout,
                    flush=True,
                )
                ok = self._process_keyword(kw, pool)
                self.state.save()

                if not ok:
                    consecutive_failures += 1
                    print(
                        f"  -> FAILED (site blocked?) — {consecutive_failures} in a row",
                        flush=True,
                    )
                    if consecutive_failures >= config.CONSECUTIVE_FAILURE_THRESHOLD:
                        print(
                            f"  {consecutive_failures} keywords failed in a row — site looks "
                            f"blocked. Pausing {config.LONG_PAUSE_SECONDS/60:.0f} min before retrying...",
                            flush=True,
                        )
                        logger.warning(
                            "%s: %s consecutive failures, long pause %ss",
                            self.country,
                            consecutive_failures,
                            config.LONG_PAUSE_SECONDS,
                        )
                        time.sleep(config.LONG_PAUSE_SECONDS)
                        consecutive_failures = 0
                    continue

                consecutive_failures = 0
                print(
                    f"  -> done: {self.stats.companies_scraped_this_keyword} new companies "
                    f"scraped for {kw.text!r} (total so far: {len(self.state.companies)})",
                    flush=True,
                )
                i += 1

    def _process_keyword(self, kw: Keyword, pool: ThreadPoolExecutor) -> bool:
        """Returns False only when the search itself couldn't be fetched at
        all (site blocked) — used to detect a sustained block. Zero-result
        keywords still count as a successful search and return True.
        """
        client = get_thread_client()
        first_url = parser.build_search_url(kw.text, self.country_slug, page=1)
        try:
            html = client.get(first_url)
        except FetchError as exc:
            logger.error("Search failed for %r: %s", kw.text, exc)
            return False
        self.stats.bump_pages()

        page1 = parser.parse_search_page(html)
        if page1.no_results:
            self.state.mark_keyword_done(kw.text, zero_result=True)
            return True

        all_hits = {c.member_id: c for c in page1.companies}

        capped_last_page = min(page1.last_page, config.MAX_SEARCH_PAGES_PER_KEYWORD)
        if page1.last_page > config.MAX_SEARCH_PAGES_PER_KEYWORD:
            logger.info(
                "%r has %s pages — capping at %s",
                kw.text,
                page1.last_page,
                config.MAX_SEARCH_PAGES_PER_KEYWORD,
            )

        if capped_last_page > 1:
            page_urls = [
                parser.build_search_url(kw.text, self.country_slug, page=p)
                for p in range(2, capped_last_page + 1)
            ]
            futures = {pool.submit(self._fetch_search_page, url): url for url in page_urls}
            for future in as_completed(futures):
                hits = future.result()
                self.stats.bump_pages()
                for hit in hits:
                    all_hits.setdefault(hit.member_id, hit)

        new_hits = [h for h in all_hits.values() if not self.state.has_company(h.member_id)]
        existing_hits = [h for h in all_hits.values() if self.state.has_company(h.member_id)]

        for hit in existing_hits:
            self.state.add_keyword_to_company(hit.member_id, kw.text)

        if new_hits:
            futures = {
                pool.submit(self._scrape_company, hit): hit for hit in new_hits
            }
            for future in as_completed(futures):
                hit = futures[future]
                try:
                    row = future.result()
                except Exception as exc:  # noqa: BLE001
                    logger.error("Profile scrape failed for %s: %s", hit.name, exc)
                    continue
                if row is not None:
                    self.state.add_company(hit.member_id, row, kw.text)
                    self.stats.bump_company()
                    print(
                        f"  scraped: {row.get('company_name', hit.name)} "
                        f"({self.stats.companies_scraped_this_keyword}/{len(new_hits)} this keyword)",
                        flush=True,
                    )

        self.state.mark_keyword_done(kw.text, zero_result=False)
        return True

    @staticmethod
    def _fetch_search_page(url: str) -> list[parser.CompanyHit]:
        client = get_thread_client()
        try:
            html = client.get(url)
        except FetchError as exc:
            logger.warning("Pagination fetch failed for %s: %s", url, exc)
            return []
        return parser.parse_search_page(html).companies

    @staticmethod
    def _scrape_company(hit: parser.CompanyHit) -> dict | None:
        client = get_thread_client()
        try:
            html = client.get(hit.profile_url)
        except FetchError as exc:
            logger.warning("Profile fetch failed for %s: %s", hit.name, exc)
            return None

        data = parser.parse_profile_page(html)
        if not data.get("company_name"):
            data["company_name"] = hit.name
        data["profile_url"] = hit.profile_url

        products = list(data.get("products", []))
        products_url = data.get("products_page_url")
        if products_url and len(products) < config.MAX_PRODUCTS_PER_COMPANY:
            page = 1
            seen = {p.lower() for p in products}
            while len(products) < config.MAX_PRODUCTS_PER_COMPANY:
                url = parser.build_products_page_url(products_url, page)
                try:
                    p_html = client.get(url)
                except FetchError as exc:
                    logger.warning("Products page fetch failed for %s: %s", hit.name, exc)
                    break
                names, has_next = parser.parse_products_page(p_html)
                if page == 1 and not names:
                    break
                for name in names:
                    if name.lower() not in seen:
                        seen.add(name.lower())
                        products.append(name)
                        if len(products) >= config.MAX_PRODUCTS_PER_COMPANY:
                            break
                if not has_next or len(products) >= config.MAX_PRODUCTS_PER_COMPANY:
                    break
                page += 1
        data["products"] = products[: config.MAX_PRODUCTS_PER_COMPANY]
        return data
