"""Load YAML config and resolve project paths."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def project_root() -> Path:
    return PROJECT_ROOT


def load_yaml(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def load_settings() -> dict[str, Any]:
    return load_yaml(PROJECT_ROOT / "config" / "settings.yaml")


def load_geo_registry() -> dict[str, Any]:
    return load_yaml(PROJECT_ROOT / "config" / "geo_registry.yaml")


def resolve_path(relative: str) -> Path:
    return PROJECT_ROOT / relative


def db_path(continent: str, country_slug: str, suffix: str, root: str = "data") -> Path:
    path = PROJECT_ROOT / root / continent / f"{country_slug}_{suffix}.db"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def load_scraped_company_ids_from_suffixes(
    continent: str,
    country_slug: str,
    suffixes: list[str],
    *,
    exclude_suffix: str | None = None,
) -> set[str]:
    """Load company_ids with profile_scraped=1 from other country DBs."""
    import sqlite3

    scraped: set[str] = set()
    for suffix in suffixes:
        if exclude_suffix and suffix == exclude_suffix:
            continue
        path = PROJECT_ROOT / "data" / continent / f"{country_slug}_{suffix}.db"
        if not path.exists():
            continue
        conn = sqlite3.connect(path)
        try:
            rows = conn.execute(
                "SELECT company_id FROM companies_unique WHERE profile_scraped = 1"
            ).fetchall()
            scraped.update(str(r[0]) for r in rows)
        except sqlite3.Error:
            pass
        finally:
            conn.close()
    return scraped


def output_dir(continent: str, root: str = "output") -> Path:
    path = PROJECT_ROOT / root / continent
    path.mkdir(parents=True, exist_ok=True)
    return path


def log_dir(continent: str, root: str = "logs") -> Path:
    path = PROJECT_ROOT / root / continent
    path.mkdir(parents=True, exist_ok=True)
    return path


def browser_state_path(country_slug: str) -> Path:
    """Per-country cookie/session file.

    Countries can be scraped in parallel (run_all_countries.py) — each needs its
    own storage_state file so concurrent browser sessions don't race on writing
    the same JSON file.
    """
    path = PROJECT_ROOT / "data" / f"browser_state_{country_slug}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path
