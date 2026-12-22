"""Map a keyword's entity/category label to GrowIQX role flags.

Source data (entity_role_map.csv) tags each of the 63 taxonomy categories with
Manufacturer / Distributor / Buyer-operator / Service-advisory flags. Some
categories appear more than once in that sheet (once per distinguishing note),
so duplicates are merged with "any Yes wins" and notes are concatenated.
"""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass, field
from functools import lru_cache

from src.config_loader import load_settings, resolve_path

_MENTION_SUFFIX_RE = re.compile(
    r"\s*\((?:\d+(?:st|nd|rd|th)?\s*mention|\d+|first|second|third)\)\s*$",
    re.IGNORECASE,
)


def _normalize(label: str) -> str:
    text = label.replace("‑", "-")  # non-breaking hyphen -> regular hyphen
    text = _MENTION_SUFFIX_RE.sub("", text)
    text = re.sub(r"\s+", " ", text).strip().lower()
    return text


def _to_bool(value: str) -> bool:
    return value.strip().lower() in ("yes", "sometimes", "possibly")


@dataclass
class RoleInfo:
    category: str
    is_manufacturer: bool = False
    is_distributor: bool = False
    is_buyer_operator: bool = False
    is_service_advisory: bool = False
    notes: list[str] = field(default_factory=list)

    @property
    def role_tags(self) -> str:
        tags = []
        if self.is_manufacturer:
            tags.append("Manufacturer")
        if self.is_distributor:
            tags.append("Distributor")
        if self.is_buyer_operator:
            tags.append("Buyer/Operator")
        if self.is_service_advisory:
            tags.append("Service/Advisory")
        return "; ".join(tags)


@lru_cache(maxsize=1)
def _load_role_map() -> dict[str, RoleInfo]:
    settings = load_settings()
    path = resolve_path(settings.get("entity_role_map_file", "entity_role_map.csv"))
    roles: dict[str, RoleInfo] = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            raw_label = (row.get("Entity / role") or "").strip()
            if not raw_label:
                continue
            key = _normalize(raw_label)
            info = roles.setdefault(key, RoleInfo(category=raw_label))
            info.is_manufacturer |= _to_bool(row.get("Manufacturer?", ""))
            info.is_distributor |= _to_bool(row.get("Distributor?", ""))
            info.is_buyer_operator |= _to_bool(row.get("Buyer / operator?", ""))
            info.is_service_advisory |= _to_bool(row.get("Service / advisory?", ""))
            note = (row.get("Notes") or "").strip()
            if note:
                info.notes.append(note)
    return roles


def lookup_role(category_label: str) -> RoleInfo:
    """Look up role flags for a category label; returns an empty RoleInfo if unknown."""
    roles = _load_role_map()
    key = _normalize(category_label)
    return roles.get(key, RoleInfo(category=category_label))
