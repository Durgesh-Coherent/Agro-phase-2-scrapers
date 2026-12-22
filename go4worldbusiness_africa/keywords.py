"""Load and order the keyword list for a scraping run (List 2 format)."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

import config


@dataclass
class Keyword:
    text: str
    entities: str
    group: str
    priority: int


def load_keywords(path: Path | None = None) -> list[Keyword]:
    """Read keywords CSV. Supports both formats:
    - List 2: Category, Entity #, Entity, Rank, Search Term
    - Original: Keyword, Entities, Group, Priority
    """
    path = path or config.KEYWORDS_FILE
    rows: list[Keyword] = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if "Search Term" in row:
                text = (row.get("Search Term") or "").strip()
                entities_val = (row.get("Entity") or "").strip()
                group = (row.get("Category") or "").strip()
                priority = int(row.get("Rank") or 1)
            else:
                text = (row.get("Keyword") or "").strip()
                entities_val = (row.get("Entities") or "").strip()
                group = (row.get("Group") or "").strip()
                priority = int(row.get("Priority", 1) or 1)
            if text:
                rows.append(
                    Keyword(
                        text=text,
                        entities=entities_val,
                        group=group,
                        priority=priority,
                    )
                )
    rows.sort(key=lambda k: k.priority)
    return rows
