"""Region (country or continent) lookup from geo_registry.yaml."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from src.config_loader import load_geo_registry


@dataclass(frozen=True)
class CountryInfo:
    name: str
    slug: str
    continent: str
    region_type: str  # "country" or "continent"
    incountryid: str
    incountry: str
    incontinentid: str
    incontinent: str

    @property
    def location_triple(self) -> str:
        if self.region_type == "continent":
            return f"{self.incontinentid},{self.incontinent},{self.name}"
        return f"{self.incountryid},{self.incountry},{self.name}"


def list_regions() -> list[CountryInfo]:
    registry = load_geo_registry()
    regions: list[CountryInfo] = []
    for continent in registry.get("continents", []):
        code = continent["code"]
        cont_id = str(continent.get("incontinentid", ""))
        cont_name = continent.get("incontinent", "")
        if cont_id and cont_name:
            regions.append(
                CountryInfo(
                    name=continent.get("name", code),
                    slug=code.lower(),
                    continent=code,
                    region_type="continent",
                    incountryid="",
                    incountry="",
                    incontinentid=cont_id,
                    incontinent=cont_name,
                )
            )
        for c in continent.get("countries", []):
            regions.append(
                CountryInfo(
                    name=c["name"],
                    slug=c["slug"],
                    continent=code,
                    region_type="country",
                    incountryid=str(c["incountryid"]),
                    incountry=c["incountry"],
                    incontinentid=cont_id,
                    incontinent=cont_name,
                )
            )
    return regions


def list_countries() -> list[CountryInfo]:
    return [r for r in list_regions() if r.region_type == "country"]


def get_country(name: str) -> CountryInfo:
    normalized = name.strip().lower()
    for region in list_regions():
        if region.name.lower() == normalized or region.slug.replace("_", " ") == normalized:
            return region
    available = ", ".join(r.name for r in list_regions())
    raise ValueError(f"Unknown region '{name}'. Available: {available}")


def country_by_slug(slug: str) -> CountryInfo | None:
    for region in list_regions():
        if region.slug == slug:
            return region
    return None
