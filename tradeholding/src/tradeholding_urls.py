"""TradeHolding URL builders."""

from __future__ import annotations

from urllib.parse import quote

from src.geo import CountryInfo

BASE = "https://www.tradeholding.net"


def _term_path(search_term: str) -> str:
    return quote(search_term.replace(" ", "+"), safe="+-")


def build_search_url(
    country: CountryInfo,
    search_term: str,
    search_term_condition: int = 2,
    page_offset: int = 0,
) -> str:
    term = _term_path(search_term)
    url = (
        f"{BASE}/default.cgi/action/viewcompanies/"
        f"searchterm/{term}/"
        f"searchtermcondition/{search_term_condition}/"
    )
    if country.region_type == "continent":
        url += (
            f"incontinentid/{country.incontinentid}/"
            f"incontinent/{country.incontinent}/"
        )
    else:
        url += (
            f"incountryid/{country.incountryid}/"
            f"incountry/{country.incountry}/"
        )
    if page_offset > 0:
        url += f"from/{page_offset}/"
    return url


def build_profile_url(company_id: str) -> str:
    return f"{BASE}/default.cgi/action/viewcompanies/companyid/{company_id}/"


def build_company_products_url(company_id: str, page_offset: int = 0) -> str:
    url = f"{BASE}/default.cgi/action/viewproducts/companyid/{company_id}/"
    if page_offset > 0:
        url += f"from/{page_offset}/"
    return url
