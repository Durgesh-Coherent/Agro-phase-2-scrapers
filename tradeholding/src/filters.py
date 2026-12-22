"""Keyword combo iterator for location x entity_group x search_term."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

from src.geo import CountryInfo
from src.terms_loader import KeywordRow


@dataclass(frozen=True)
class SearchCombo:
    combo_id: str
    location_triple: str
    entity_group: str
    search_term: str
    category: str
    priority: int
    country: CountryInfo

    @staticmethod
    def make(country: CountryInfo, keyword: KeywordRow) -> "SearchCombo":
        location = country.location_triple
        raw = f"{location}|{keyword.entity_group}|{keyword.search_term}"
        combo_id = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]
        return SearchCombo(
            combo_id=combo_id,
            location_triple=location,
            entity_group=keyword.entity_group,
            search_term=keyword.search_term,
            category=keyword.category,
            priority=keyword.priority,
            country=country,
        )


def iter_combos(
    country: CountryInfo,
    keywords: list[KeywordRow],
    max_combos: int | None = None,
) -> list[SearchCombo]:
    combos = [SearchCombo.make(country, kw) for kw in keywords]
    if max_combos is not None and max_combos > 0:
        combos = combos[:max_combos]
    return combos
