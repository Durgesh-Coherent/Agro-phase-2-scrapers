"""TradeHolding company product showroom listing parser."""

from __future__ import annotations

import re
from html import unescape
from typing import Any
from urllib.parse import urljoin

BASE = "https://www.tradeholding.net"

PRODUCT_LINK_RE = re.compile(
    r'href="(/default\.cgi/action/viewproducts/productid/(\d+)/productname/[^"]+)"[^>]*>\s*<b>([^<]+)</b>',
    re.IGNORECASE,
)
PRODUCT_COUNT_RE = re.compile(
    r"(\d+)\s+Products?\s+found",
    re.IGNORECASE,
)
SHOWING_RE = re.compile(
    r"Showing results from\s+(\d+)\s+to\s+(\d+)",
    re.IGNORECASE,
)
NEXT_PAGE_RE = re.compile(
    r'href="(/default\.cgi/action/viewproducts/[^"]+/from/(\d+)/)"[^>]*>\s*Next Page',
    re.IGNORECASE,
)


def parse_product_count(html: str) -> int:
    m = PRODUCT_COUNT_RE.search(html)
    return int(m.group(1)) if m else 0


def parse_company_products(html: str) -> list[str]:
    """Extract product names from a company's product showroom page."""
    return [item["name"] for item in parse_company_products_detailed(html)]


def parse_company_products_detailed(html: str) -> list[dict[str, Any]]:
    """Extract product name + id + URL from a company's product showroom page."""
    items: list[dict[str, Any]] = []
    seen: set[str] = set()
    for m in PRODUCT_LINK_RE.finditer(html):
        name = unescape(m.group(3).strip())
        key = name.lower()
        if name and key not in seen:
            seen.add(key)
            items.append(
                {
                    "name": name,
                    "product_id": m.group(2),
                    "product_url": urljoin(BASE, m.group(1)),
                }
            )
    return items


def parse_products_next_page(
    html: str,
    current_offset: int,
    results_per_page: int = 20,
) -> int | None:
    m = NEXT_PAGE_RE.search(html)
    if m:
        return int(m.group(2))
    showing = SHOWING_RE.search(html)
    count = parse_product_count(html)
    if showing and count > 0:
        end = int(showing.group(2))
        if end < count:
            return current_offset + results_per_page
    return None
