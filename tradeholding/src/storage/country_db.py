"""Per-country SQLite storage, resume tracking, and CSV export."""

from __future__ import annotations

import csv
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class CountryDB:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self._init_schema()

    def close(self) -> None:
        self.conn.close()

    def _init_schema(self) -> None:
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS run_meta (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                started_at TEXT,
                last_updated_at TEXT,
                country_name TEXT,
                continent TEXT,
                mode TEXT
            );

            CREATE TABLE IF NOT EXISTS scrape_progress (
                combo_id TEXT PRIMARY KEY,
                location_triple TEXT NOT NULL,
                entity_group TEXT NOT NULL,
                search_term TEXT NOT NULL,
                category TEXT,
                priority INTEGER,
                status TEXT NOT NULL DEFAULT 'pending',
                result_count INTEGER DEFAULT 0,
                pages_fetched INTEGER DEFAULT 0,
                started_at TEXT,
                completed_at TEXT,
                error_message TEXT
            );

            CREATE TABLE IF NOT EXISTS search_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                combo_id TEXT NOT NULL,
                company_id TEXT NOT NULL,
                company_name TEXT,
                profile_url TEXT,
                location TEXT,
                snippet TEXT,
                logo_url TEXT,
                raw_json TEXT,
                entity_group TEXT,
                search_term TEXT,
                category TEXT,
                found_at TEXT,
                UNIQUE(combo_id, company_id)
            );

            CREATE TABLE IF NOT EXISTS companies_unique (
                company_id TEXT PRIMARY KEY,
                company_name TEXT,
                profile_url TEXT,
                first_seen_at TEXT,
                profile_scraped INTEGER DEFAULT 0,
                profile_scrape_status TEXT DEFAULT 'pending',
                profile_scraped_at TEXT,
                profile_error TEXT
            );

            CREATE TABLE IF NOT EXISTS company_profiles (
                company_id TEXT PRIMARY KEY,
                company_name TEXT,
                profile_url TEXT,
                description TEXT,
                website_url TEXT,
                logo_url TEXT,
                phone TEXT,
                email TEXT,
                main_city TEXT,
                main_state TEXT,
                main_country TEXT,
                contact_person TEXT,
                job_title TEXT,
                member_status TEXT,
                trade_leads_count INTEGER,
                products_count INTEGER,
                classification TEXT,
                company_type TEXT,
                selling_keywords TEXT,
                buying_keywords TEXT,
                product_list TEXT,
                product_list_detailed TEXT,
                search_term TEXT,
                category TEXT,
                source_platform TEXT,
                source_url TEXT,
                evidence_level TEXT,
                scrape_status TEXT,
                scraped_at TEXT,
                data_source TEXT DEFAULT 'tradeholding.net'
            );

            CREATE TABLE IF NOT EXISTS company_profile_raw (
                company_id TEXT PRIMARY KEY,
                raw_html TEXT,
                raw_json TEXT,
                scraped_at TEXT
            );

            CREATE INDEX IF NOT EXISTS idx_search_results_combo ON search_results(combo_id);
            CREATE INDEX IF NOT EXISTS idx_scrape_progress_status ON scrape_progress(status);
            """
        )
        self.conn.commit()

    def init_run_meta(self, country_name: str, continent: str, mode: str = "discovery") -> None:
        now = _utc_now()
        self.conn.execute(
            """
            INSERT INTO run_meta (id, started_at, last_updated_at, country_name, continent, mode)
            VALUES (1, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                last_updated_at = excluded.last_updated_at,
                country_name = excluded.country_name,
                continent = excluded.continent,
                mode = excluded.mode
            """,
            (now, now, country_name, continent, mode),
        )
        self.conn.commit()

    def touch_run_meta(self) -> None:
        self.conn.execute(
            "UPDATE run_meta SET last_updated_at = ? WHERE id = 1",
            (_utc_now(),),
        )
        self.conn.commit()

    def combo_should_skip(self, combo_id: str, force_rerun: bool) -> bool:
        if force_rerun:
            return False
        row = self.conn.execute(
            "SELECT status FROM scrape_progress WHERE combo_id = ?",
            (combo_id,),
        ).fetchone()
        if not row:
            return False
        return row["status"] in ("done", "empty")

    def mark_combo_in_progress(self, combo: dict[str, Any]) -> None:
        now = _utc_now()
        self.conn.execute(
            """
            INSERT INTO scrape_progress (
                combo_id, location_triple, entity_group, search_term, category, priority,
                status, started_at, result_count, pages_fetched
            ) VALUES (?, ?, ?, ?, ?, ?, 'in_progress', ?, 0, 0)
            ON CONFLICT(combo_id) DO UPDATE SET
                status = 'in_progress',
                started_at = ?,
                completed_at = NULL,
                error_message = NULL
            """,
            (
                combo["combo_id"],
                combo["location_triple"],
                combo["entity_group"],
                combo["search_term"],
                combo.get("category"),
                combo.get("priority"),
                now,
                now,
            ),
        )
        self.conn.commit()

    def mark_combo_done(
        self,
        combo_id: str,
        result_count: int,
        pages_fetched: int,
        empty: bool = False,
    ) -> None:
        status = "empty" if empty else "done"
        self.conn.execute(
            """
            UPDATE scrape_progress SET
                status = ?,
                result_count = ?,
                pages_fetched = ?,
                completed_at = ?
            WHERE combo_id = ?
            """,
            (status, result_count, pages_fetched, _utc_now(), combo_id),
        )
        self.conn.commit()

    def mark_combo_failed(self, combo_id: str, error: str) -> None:
        self.conn.execute(
            """
            UPDATE scrape_progress SET
                status = 'failed',
                error_message = ?,
                completed_at = ?
            WHERE combo_id = ?
            """,
            (error[:2000], _utc_now(), combo_id),
        )
        self.conn.commit()

    def upsert_company_unique(self, company_id: str, company_name: str, profile_url: str) -> bool:
        """Returns True if company is new."""
        now = _utc_now()
        cur = self.conn.execute(
            "SELECT company_id FROM companies_unique WHERE company_id = ?",
            (company_id,),
        )
        if cur.fetchone():
            return False
        self.conn.execute(
            """
            INSERT INTO companies_unique (company_id, company_name, profile_url, first_seen_at)
            VALUES (?, ?, ?, ?)
            """,
            (company_id, company_name, profile_url, now),
        )
        return True

    def needs_profile_scrape(self, company_id: str) -> bool:
        row = self.conn.execute(
            "SELECT profile_scraped FROM companies_unique WHERE company_id = ?",
            (company_id,),
        ).fetchone()
        if not row:
            return True
        return row["profile_scraped"] != 1

    def mark_profile_skipped_existing(self, company_id: str) -> None:
        """Mark scraped without fetching — already have profile in another run/DB."""
        now = _utc_now()
        self.conn.execute(
            """
            UPDATE companies_unique SET
                profile_scraped = 1,
                profile_scrape_status = 'skipped_existing',
                profile_scraped_at = ?,
                profile_error = NULL
            WHERE company_id = ?
            """,
            (now, company_id),
        )

    def insert_search_result(self, row: dict[str, Any]) -> None:
        self.conn.execute(
            """
            INSERT OR IGNORE INTO search_results (
                combo_id, company_id, company_name, profile_url,
                location, snippet, logo_url, raw_json,
                entity_group, search_term, category, found_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                row["combo_id"],
                row["company_id"],
                row.get("company_name"),
                row.get("profile_url"),
                row.get("location"),
                row.get("snippet"),
                row.get("logo_url"),
                json.dumps(row.get("raw", {}), ensure_ascii=False),
                row.get("entity_group"),
                row.get("search_term"),
                row.get("category"),
                _utc_now(),
            ),
        )

    def save_profile(
        self,
        profile: dict[str, Any],
        raw_html: str,
        status: str = "scraped",
    ) -> None:
        now = _utc_now()
        cid = profile["company_id"]
        self.conn.execute(
            """
            INSERT INTO company_profiles (
                company_id, company_name, profile_url, description, website_url,
                logo_url, phone, email, main_city, main_state, main_country,
                contact_person, job_title, member_status, trade_leads_count,
                products_count, classification, company_type, selling_keywords,
                buying_keywords, product_list, product_list_detailed,
                search_term, category,
                source_platform, source_url, evidence_level,
                scrape_status, scraped_at, data_source
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(company_id) DO UPDATE SET
                company_name = excluded.company_name,
                profile_url = excluded.profile_url,
                description = excluded.description,
                contact_person = excluded.contact_person,
                job_title = excluded.job_title,
                main_city = excluded.main_city,
                main_state = excluded.main_state,
                main_country = excluded.main_country,
                member_status = excluded.member_status,
                trade_leads_count = excluded.trade_leads_count,
                products_count = excluded.products_count,
                classification = excluded.classification,
                company_type = excluded.company_type,
                selling_keywords = excluded.selling_keywords,
                buying_keywords = excluded.buying_keywords,
                product_list = excluded.product_list,
                product_list_detailed = excluded.product_list_detailed,
                search_term = excluded.search_term,
                category = excluded.category,
                source_platform = excluded.source_platform,
                source_url = excluded.source_url,
                evidence_level = excluded.evidence_level,
                scrape_status = excluded.scrape_status,
                scraped_at = excluded.scraped_at
            """,
            (
                cid,
                profile.get("company_name"),
                profile.get("profile_url"),
                profile.get("description"),
                profile.get("website_url"),
                profile.get("logo_url"),
                profile.get("phone"),
                profile.get("email"),
                profile.get("main_city"),
                profile.get("main_state"),
                profile.get("main_country"),
                profile.get("contact_person"),
                profile.get("job_title"),
                profile.get("member_status"),
                profile.get("trade_leads_count"),
                profile.get("products_count"),
                profile.get("classification"),
                profile.get("company_type"),
                profile.get("selling_keywords"),
                profile.get("buying_keywords"),
                profile.get("product_list"),
                profile.get("product_list_detailed"),
                profile.get("search_term"),
                profile.get("category"),
                profile.get("source_platform"),
                profile.get("source_url"),
                profile.get("evidence_level"),
                status,
                now,
                profile.get("data_source", "tradeholding.net"),
            ),
        )
        self.conn.execute(
            """
            INSERT INTO company_profile_raw (company_id, raw_html, raw_json, scraped_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(company_id) DO UPDATE SET
                raw_html = excluded.raw_html,
                raw_json = excluded.raw_json,
                scraped_at = excluded.scraped_at
            """,
            (cid, raw_html, json.dumps(profile, ensure_ascii=False), now),
        )
        self.conn.execute(
            """
            UPDATE companies_unique SET
                profile_scraped = 1,
                profile_scrape_status = ?,
                profile_scraped_at = ?,
                profile_error = NULL,
                company_name = COALESCE(?, company_name)
            WHERE company_id = ?
            """,
            (status, now, profile.get("company_name"), cid),
        )

    def mark_profile_failed(self, company_id: str, error: str) -> None:
        self.conn.execute(
            """
            UPDATE companies_unique SET
                profile_scrape_status = 'failed',
                profile_error = ?
            WHERE company_id = ?
            """,
            (error[:2000], company_id),
        )

    def commit(self) -> None:
        self.conn.commit()

    def progress_summary(self) -> dict[str, Any]:
        combos = self.conn.execute(
            """
            SELECT status, COUNT(*) AS cnt FROM scrape_progress GROUP BY status
            """
        ).fetchall()
        combo_stats = {r["status"]: r["cnt"] for r in combos}
        total_combos = sum(combo_stats.values())
        companies = self.conn.execute("SELECT COUNT(*) AS cnt FROM companies_unique").fetchone()
        profiles = self.conn.execute(
            "SELECT COUNT(*) AS cnt FROM companies_unique WHERE profile_scraped = 1"
        ).fetchone()
        search_hits = self.conn.execute("SELECT COUNT(*) AS cnt FROM search_results").fetchone()
        return {
            "combo_stats": combo_stats,
            "total_combos": total_combos,
            "unique_companies": companies["cnt"] if companies else 0,
            "profiles_scraped": profiles["cnt"] if profiles else 0,
            "search_hits": search_hits["cnt"] if search_hits else 0,
        }


def export_country_csv(db: CountryDB, output_dir: Path, prefix: str) -> tuple[Path, Path]:
    search_path = output_dir / f"{prefix}_search_results.csv"
    unique_path = output_dir / f"{prefix}_companies_unique.csv"

    search_cols = [
        "combo_id", "company_id", "company_name", "profile_url", "location",
        "snippet", "logo_url", "entity_group", "search_term", "category", "found_at",
    ]
    rows = db.conn.execute(
        f"SELECT {', '.join(search_cols)} FROM search_results ORDER BY id"
    ).fetchall()
    with search_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=search_cols)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row[k] for k in search_cols})

    unique_cols = [
        "company_id", "company_name", "profile_url", "first_seen_at",
        "profile_scraped", "profile_scrape_status", "profile_scraped_at", "profile_error",
    ]
    rows = db.conn.execute(
        f"SELECT {', '.join(unique_cols)} FROM companies_unique ORDER BY first_seen_at"
    ).fetchall()
    with unique_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=unique_cols)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row[k] for k in unique_cols})

    return search_path, unique_path


def export_profile_csv(db: CountryDB, output_dir: Path, prefix: str) -> Path:
    profile_path = output_dir / f"{prefix}_company_profiles.csv"
    cols = [
        "company_id", "company_name", "profile_url", "description", "website_url",
        "logo_url", "phone", "email", "main_city", "main_state", "main_country",
        "contact_person", "job_title", "member_status", "trade_leads_count",
        "products_count", "classification", "company_type", "selling_keywords",
        "buying_keywords", "product_list", "product_list_detailed",
        "search_term", "category",
        "source_platform", "source_url", "evidence_level",
        "scrape_status", "scraped_at", "data_source",
    ]
    rows = db.conn.execute(
        f"SELECT {', '.join(cols)} FROM company_profiles ORDER BY scraped_at"
    ).fetchall()
    with profile_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=cols)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row[k] for k in cols})
    return profile_path
