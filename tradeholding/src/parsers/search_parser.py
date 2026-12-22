"""TradeHolding search result list parser."""

from __future__ import annotations

import re
from html import unescape
from typing import Any
from urllib.parse import urljoin

BASE = "https://www.tradeholding.net"

COMPANY_LINK_RE = re.compile(
    r'<a\s+href="(/default\.cgi/action/viewcompanies/companyid/(\d+)/)"[^>]*>\s*<b>([^<]+)</b>\s*</a>',
    re.IGNORECASE,
)
LOGO_RE = re.compile(
    r'companyid/(\d+)/"[^>]*>\s*<img[^>]+src="([^"]+)"',
    re.IGNORECASE,
)
MEMBER_SINCE_RE = re.compile(
    r"Member since.*?<a[^>]*><B>([^<]+)</B></a>\s*-\s*([^<]+)",
    re.IGNORECASE | re.DOTALL,
)
RESULT_COUNT_RE = re.compile(
    r"(\d+)\s+Compan(?:y|ies)\s+found",
    re.IGNORECASE,
)
SHOWING_RE = re.compile(
    r"Showing results from\s+(\d+)\s+to\s+(\d+)",
    re.IGNORECASE,
)
NEXT_PAGE_RE = re.compile(
    r'href="(/default\.cgi/action/viewcompanies/[^"]+/from/(\d+)/)"[^>]*>\s*Next Page',
    re.IGNORECASE,
)
BTYPE_RE = re.compile(
    r"Primary Business Type\(s\):\s*<B>(?:<a[^>]*>)?([^<]+)",
    re.IGNORECASE,
)


def _strip_tags(html: str) -> str:
    text = re.sub(r"<br\s*/?>", "\n", html, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    text = unescape(re.sub(r"\s+", " ", text)).strip()
    return text


def parse_result_count(html: str) -> int:
    m = RESULT_COUNT_RE.search(html)
    return int(m.group(1)) if m else 0


def parse_has_next_page(html: str, current_offset: int, results_per_page: int) -> int | None:
    m = NEXT_PAGE_RE.search(html)
    if m:
        return int(m.group(2))
    showing = SHOWING_RE.search(html)
    count = parse_result_count(html)
    if showing and count > 0:
        end = int(showing.group(2))
        if end < count:
            return current_offset + results_per_page
    return None


def parse_search_results(html: str) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    seen: set[str] = set()

    for m in COMPANY_LINK_RE.finditer(html):
        company_id = m.group(2)
        if company_id in seen:
            continue
        seen.add(company_id)
        profile_path = m.group(1)
        company_name = unescape(m.group(3).strip())
        start = m.end()
        chunk = html[start : start + 2500]

        snippet = ""
        br_idx = chunk.find("<BR>")
        if br_idx >= 0:
            after_br = chunk[br_idx + 4 :]
            italic_end = after_br.find("</font>")
            if italic_end > 0:
                snippet = _strip_tags(after_br[:italic_end])
            else:
                snippet = _strip_tags(after_br[:500])

        location = ""
        loc_m = MEMBER_SINCE_RE.search(chunk)
        if loc_m:
            location = f"{unescape(loc_m.group(1).strip())} - {unescape(loc_m.group(2).strip())}"

        logo_url = ""
        logo_m = LOGO_RE.search(html[: m.start() + 500] + chunk[:800])
        if logo_m and logo_m.group(1) == company_id:
            logo_url = logo_m.group(2)

        btype = ""
        btype_m = BTYPE_RE.search(chunk)
        if btype_m:
            btype = unescape(btype_m.group(1).strip())

        results.append(
            {
                "company_id": company_id,
                "company_name": company_name,
                "profile_url": urljoin(BASE, profile_path),
                "location": location,
                "snippet": snippet[:2000] if snippet else "",
                "logo_url": logo_url,
                "business_type": btype,
            }
        )

    return results
