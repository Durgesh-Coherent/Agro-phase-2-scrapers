"""HTML parsing for go4worldbusiness.com search results and company profiles."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from urllib.parse import urljoin

from bs4 import BeautifulSoup

import config

PROFILE_LINK_RE = re.compile(r"/member/view/(\d+)/([a-z0-9-]+)\.html", re.I)


@dataclass
class CompanyHit:
    member_id: str
    name: str
    profile_url: str


@dataclass
class SearchPageResult:
    companies: list[CompanyHit] = field(default_factory=list)
    last_page: int = 1
    no_results: bool = False


def build_search_url(keyword: str, country_slug: str, page: int = 1) -> str:
    params = (
        f"searchText={keyword.replace(' ', '+')}"
        f"&countryFilter%5B0%5D={country_slug}"
        f"&BuyersOrSuppliers=suppliers"
    )
    if page > 1:
        params += f"&pg_suppliers={page}"
    return f"{config.BASE_URL}{config.SEARCH_PATH}?{params}"


def parse_search_page(html: str) -> SearchPageResult:
    soup = BeautifulSoup(html, "html.parser")
    result = SearchPageResult()

    if re.search(r"no results\b", html, re.I):
        result.no_results = True

    seen: set[str] = set()
    for link in soup.select("a.product-member-company-link"):
        href = (link.get("href") or "").strip()
        match = PROFILE_LINK_RE.search(href)
        if not match:
            continue
        member_id = match.group(1)
        if member_id in seen:
            continue
        name_el = link.select_one(".product-member-company-name")
        name = name_el.get_text(strip=True) if name_el else link.get_text(strip=True)
        if not name:
            continue
        seen.add(member_id)
        result.companies.append(
            CompanyHit(
                member_id=member_id,
                name=name,
                profile_url=urljoin(config.BASE_URL, href),
            )
        )

    if not result.companies and not result.no_results:
        result.no_results = True

    last_page = 1
    for link in soup.select("a[href*='pg_suppliers=']"):
        href = link.get("href") or ""
        m = re.search(r"pg_suppliers=(\d+)", href)
        if m:
            last_page = max(last_page, int(m.group(1)))
    result.last_page = last_page
    return result


def _clean(text: str | None) -> str:
    if not text:
        return ""
    return re.sub(r"\s+", " ", text).strip()


def parse_profile_page(html: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    data: dict = {
        "company_name": "",
        "primary_business": "",
        "established": "",
        "annual_sales": "",
        "role": "",
        "deal_focus": "",
        "address": "",
        "city": "",
        "country": "",
        "website": "",
        "contact_person": "",
        "designation": "",
        "phone": "",
        "products": [],
        "products_page_url": "",
        "products_listed_count": "",
    }

    title_el = soup.select_one("h1")
    if title_el:
        data["company_name"] = _clean(title_el.get_text())

    field_map = {
        "primary business": "primary_business",
        "established": "established",
        "annual sales": "annual_sales",
        "role": "role",
        "deal focus": "deal_focus",
        "products listed": "products_listed_count",
    }
    for fact in soup.select(".mn-fact"):
        label_el = fact.select_one("small")
        value_el = fact.select_one("strong")
        if not label_el or not value_el:
            continue
        label = _clean(label_el.get_text()).lower()
        key = field_map.get(label)
        if key:
            data[key] = _clean(value_el.get_text())

    address_el = soup.select_one(".pn-contact-member-details address")
    if address_el:
        segments = re.split(r"<br\s*/?>", str(address_el), flags=re.I)
        addr_lines = []
        for seg in segments:
            seg_soup = BeautifulSoup(seg, "html.parser")
            line = _clean(seg_soup.get_text(" "))
            if not line:
                continue
            lower = line.lower()
            if lower.startswith("website:"):
                link = seg_soup.select_one("a[href]")
                data["website"] = (
                    (link.get("href") or "").strip() if link else line.split(":", 1)[-1].strip()
                )
            elif lower.startswith("contact person:"):
                data["contact_person"] = line.split(":", 1)[-1].strip()
            elif lower.startswith("designation:"):
                data["designation"] = line.split(":", 1)[-1].strip()
            elif lower.startswith("phone:"):
                data["phone"] = line.split(":", 1)[-1].strip()
            elif line == data["company_name"]:
                continue
            else:
                addr_lines.append(line)
        if addr_lines:
            data["country"] = addr_lines[-1]
            city_postal = addr_lines[-2] if len(addr_lines) > 1 else ""
            data["city"] = _clean(re.sub(r"\d+", "", city_postal))
            street_lines = addr_lines[:-2] if len(addr_lines) > 2 else addr_lines[:-1]
            data["address"] = ", ".join(street_lines)

    for link in soup.select("a[href*='/member/view/products/']"):
        href = (link.get("href") or "").strip()
        if href:
            data["products_page_url"] = urljoin(config.BASE_URL, href)
            break

    data["products"] = _extract_product_names(soup)
    return data


def _extract_product_names(soup: BeautifulSoup) -> list[str]:
    names: list[str] = []
    seen: set[str] = set()

    cards = soup.select("article.mn-product-card, .mn-product-card")
    for card in cards:
        heading = card.select_one("h3, h2")
        name = _clean(heading.get_text()) if heading else ""
        if not name:
            link = card.select_one("a[aria-label^='View ']")
            if link:
                name = _aria_label_to_name(link.get("aria-label") or "")
        if name and name.lower() not in seen:
            seen.add(name.lower())
            names.append(name)

    if not names:
        for link in soup.select("a[href*='/pref_product/view/'][aria-label^='View ']"):
            name = _aria_label_to_name(link.get("aria-label") or "")
            if name and name.lower() not in seen:
                seen.add(name.lower())
                names.append(name)

    return names


def _aria_label_to_name(aria: str) -> str:
    aria = _clean(aria)
    if aria.lower().startswith("view ") and aria.lower().endswith(" details"):
        return aria[5:-8].strip()
    return aria


def parse_products_page(html: str) -> tuple[list[str], bool]:
    """Return (product_names, has_next_page)."""
    soup = BeautifulSoup(html, "html.parser")
    names = _extract_product_names(soup)

    has_next = False
    current_page_link = soup.select_one("li.active a, li.active span")
    current_page = 1
    if current_page_link:
        text = _clean(current_page_link.get_text())
        if text.isdigit():
            current_page = int(text)
    for link in soup.select("a[href*='pg='], a[href*='page=']"):
        href = link.get("href") or ""
        m = re.search(r"[?&](?:pg|page)=(\d+)", href)
        if m and int(m.group(1)) == current_page + 1:
            has_next = True
            break

    return names, has_next


def build_products_page_url(products_url: str, page: int) -> str:
    if page <= 1:
        return products_url
    sep = "&" if "?" in products_url else "?"
    return f"{products_url}{sep}pg={page}"
