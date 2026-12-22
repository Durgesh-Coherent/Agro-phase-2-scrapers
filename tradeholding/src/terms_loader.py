"""Load seed keyword CSV (agri_keywords_master_v2.csv: Keyword, Entities, Group, Priority)."""

from __future__ import annotations

import csv
from dataclasses import dataclass

from src.config_loader import load_settings, resolve_path


@dataclass(frozen=True)
class KeywordRow:
    entity_group: str
    search_term: str
    category: str
    priority: int


def load_keywords(
    entity_group: str | None = None,
    search_term_limit: int | None = None,
    priority: int | None = None,
) -> list[KeywordRow]:
    settings = load_settings()
    terms_cfg = settings["discovery_terms_file"]
    path = resolve_path(terms_cfg["path"])
    entity_col = terms_cfg["entity_column"]
    term_col = terms_cfg["term_column"]
    category_col = terms_cfg.get("category_column")
    priority_col = terms_cfg.get("priority_column")
    group_order = settings.get("entity_groups_order", [])
    priority_order = settings.get("priority_order", [])

    rows: list[KeywordRow] = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            eg = row[entity_col].strip()
            term = row[term_col].strip()
            if not term:
                continue
            if entity_group and eg != entity_group:
                continue
            category = row.get(category_col, "").strip() if category_col else ""
            try:
                prio = int(row.get(priority_col, "").strip()) if priority_col else 0
            except (ValueError, AttributeError):
                prio = 0
            if priority is not None and prio != priority:
                continue
            rows.append(KeywordRow(entity_group=eg, search_term=term, category=category, priority=prio))

    if not entity_group:
        priority_index = {p: i for i, p in enumerate(priority_order)}
        group_index = {g: i for i, g in enumerate(group_order)}
        rows.sort(
            key=lambda r: (
                priority_index.get(r.priority, 99),
                group_index.get(r.entity_group, 99),
                r.search_term,
            )
        )

    if search_term_limit is not None and search_term_limit > 0:
        if entity_group:
            rows = rows[:search_term_limit]
        else:
            limited: list[KeywordRow] = []
            counts: dict[str, int] = {}
            for row in rows:
                n = counts.get(row.entity_group, 0)
                if n >= search_term_limit:
                    continue
                limited.append(row)
                counts[row.entity_group] = n + 1
            rows = limited

    return rows
