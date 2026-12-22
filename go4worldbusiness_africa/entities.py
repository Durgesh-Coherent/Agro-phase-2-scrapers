"""Entity taxonomy and keyword->entity lookup for List 2 CSV format."""

from __future__ import annotations

import csv
from functools import lru_cache
from pathlib import Path

import config

ENTITY_TO_GROUP: dict[str, str] = {
    "Agri inputs & solutions supplier": "Input & upstream ecosystem",
    "Aquaculture input & technology suppliers": "Input & upstream ecosystem",
    "Coco peat / substrate supplier": "Input & upstream ecosystem",
    "Crop protection & agrochemicals supplier": "Input & upstream ecosystem",
    "Fertilizers and crop nutrition supplier": "Input & upstream ecosystem",
    "Innovative agri solutions supplier": "Input & upstream ecosystem",
    "Livestock nutrition & veterinary suppliers": "Input & upstream ecosystem",
    "Seeds, crop protection, fertilizers & biologicals suppliers": "Input & upstream ecosystem",
    "Sustainable & regenerative agriculture solution providers": "Input & upstream ecosystem",
    "Farm machinery & heavy equipment OEMs": "Infrastructure, equipment & controlled-environment systems",
    "Greenhouse / CEA solutions consortium": "Infrastructure, equipment & controlled-environment systems",
    "Greenhouse construction & hydroponics providers": "Infrastructure, equipment & controlled-environment systems",
    "Greenhouse sustainability consulting & design firm": "Infrastructure, equipment & controlled-environment systems",
    "Liquid / fertilizer storage solutions provider": "Infrastructure, equipment & controlled-environment systems",
    "Plastics & infrastructure components": "Infrastructure, equipment & controlled-environment systems",
    "Vertical farming / racking systems provider": "Infrastructure, equipment & controlled-environment systems",
    "Water management & irrigation technology providers": "Infrastructure, equipment & controlled-environment systems",
    "Alternative protein & circular economy ventures": "Production-side demand entities",
    "Greenhouse & controlled-environment farming operators": "Production-side demand entities",
    "Large-scale farm owners & agribusiness groups": "Production-side demand entities",
    "Nurseries & landscaping firms": "Production-side demand entities",
    "Organic / regenerative farming operators": "Production-side demand entities",
    "Renewable energy in agriculture adopters": "Production-side demand entities",
    "Urban / vertical farming companies": "Production-side demand entities",
    "Aquaculture products & services provider": "Livestock, poultry & aquaculture operators",
    "Aquaponics & RAS operators": "Livestock, poultry & aquaculture operators",
    "Feed mill operators & nutrition managers": "Livestock, poultry & aquaculture operators",
    "Fish and shrimp farm operators": "Livestock, poultry & aquaculture operators",
    "Livestock farm operators (beef, dairy, sheep)": "Livestock, poultry & aquaculture operators",
    "Poultry farms and integrators": "Livestock, poultry & aquaculture operators",
    "Veterinary hospitals & clinics": "Livestock, poultry & aquaculture operators",
    "Agri input / equipment distributor": "Channels, trade & market access ecosystem",
    "Agri input / equipment manufacturer": "Channels, trade & market access ecosystem",
    "Dealers, distributors & importers": "Channels, trade & market access ecosystem",
    "Exporters & trading companies": "Channels, trade & market access ecosystem",
    "Regional agri trading / distribution company": "Channels, trade & market access ecosystem",
    "Supply chain & logistics decision-makers": "Channels, trade & market access ecosystem",
    "Agri-focused investors & VCs": "Institutions, capital & public-sector stakeholders",
    "Agriculture & food security authorities": "Institutions, capital & public-sector stakeholders",
    "Banks & DFIs": "Institutions, capital & public-sector stakeholders",
    "Certification bodies, labs & standards organisations": "Institutions, capital & public-sector stakeholders",
    "Regional agricultural development authorities": "Institutions, capital & public-sector stakeholders",
    "Water & irrigation authorities": "Institutions, capital & public-sector stakeholders",
    "Agri-tech, IoT, drones & robotics providers": "Technology, software & intelligence providers",
    "Agriculture strategy & CEA advisory": "Technology, software & intelligence providers",
    "Market intelligence & consulting firm": "Technology, software & intelligence providers",
    "Sustainability & impact platform": "Technology, software & intelligence providers",
    "Tech / digital solutions provider": "Technology, software & intelligence providers",
    "Farm management software & SaaS users": "Functional user groups",
    "Precision ag, drone & sensing users": "Functional user groups",
    "Smart greenhouse & livestock monitoring adopters": "Functional user groups",
}


@lru_cache(maxsize=1)
def _keyword_lookup(paths: tuple[str, ...]) -> dict[str, tuple[list[str], list[str]]]:
    """Merge keyword -> (entities, groups) across keyword CSVs.

    Supports both List 2 format (Category/Entity/Search Term) and old format.
    """
    mapping: dict[str, tuple[set[str], set[str]]] = {}
    for path_str in paths:
        path = Path(path_str)
        if not path.exists():
            continue
        with open(path, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if "Search Term" in row:
                    kw = (row.get("Search Term") or "").strip().lower()
                    if not kw:
                        continue
                    ents, groups = mapping.setdefault(kw, (set(), set()))
                    entity = (row.get("Entity") or "").strip()
                    if entity:
                        ents.add(entity)
                    category = (row.get("Category") or "").strip()
                    if category:
                        groups.add(category)
                else:
                    kw = (row.get("Keyword") or "").strip().lower()
                    if not kw:
                        continue
                    ents, groups = mapping.setdefault(kw, (set(), set()))
                    ents.update(e.strip() for e in row["Entities"].split(";") if e.strip())
                    group_raw = (row.get("Group") or "").strip()
                    if group_raw and group_raw not in {"product_goods", "service_institution"}:
                        groups.add(group_raw)
    return {kw: (sorted(e), sorted(g)) for kw, (e, g) in mapping.items()}


def entities_and_groups(
    keywords: list[str], keywords_files: tuple[Path, ...] | None = None
) -> tuple[list[str], list[str]]:
    """For a company's matched keywords, return (entities, main_groups)."""
    files = keywords_files or config.KEYWORDS_SOURCE_FILES
    kw_map = _keyword_lookup(tuple(str(p) for p in files))

    entities_set: set[str] = set()
    groups: set[str] = set()
    for kw in keywords:
        ents, kw_groups = kw_map.get(kw.strip().lower(), ([], []))
        entities_set.update(ents)
        groups.update(kw_groups)

    groups.update(ENTITY_TO_GROUP[e] for e in entities_set if e in ENTITY_TO_GROUP)

    return sorted(entities_set), sorted(groups)
