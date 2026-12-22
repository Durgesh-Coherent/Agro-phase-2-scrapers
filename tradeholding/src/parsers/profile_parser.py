"""TradeHolding company profile page parser (public fields, no login)."""

from __future__ import annotations

import re
from html import unescape
from typing import Any

LABEL_VALUE_RE = re.compile(
    r"<b>(Contact Person|Job Title|Location|Classification\(s\)|Primary Business Type\(s\)):</b></font></td>\s*"
    r'<td[^>]*><font[^>]*>(.*?)</font></td>',
    re.IGNORECASE | re.DOTALL,
)
SELLING_RE = re.compile(
    r"We are regularly <B>Selling</B>:\s*(.*?)</font>",
    re.IGNORECASE | re.DOTALL,
)
BUYING_RE = re.compile(
    r"We are regularly <B>Buying</B>:\s*(.*?)</font>",
    re.IGNORECASE | re.DOTALL,
)
MEMBER_STATUS_RE = re.compile(
    r"(Regular Member|Premium Member|Platinum Member[^<]*)",
    re.IGNORECASE,
)
TRADE_LEADS_RE = re.compile(r"<B>(\d+)</B>\s+Current Trade Leads", re.IGNORECASE)
PRODUCTS_RE = re.compile(r"<B>(\d+)</B>\s+Current Products", re.IGNORECASE)
TITLE_NAME_RE = re.compile(
    r"<title>([^<]+)</title>",
    re.IGNORECASE,
)
META_DESC_RE = re.compile(
    r'<meta\s+name="DESCRIPTION"\s+content="([^"]+)"',
    re.IGNORECASE,
)
DESC_BLOCK_RE = re.compile(
    r'<td\s+align="left"\s+bgcolor="#FFFFFF"\s+colspan=["\']?2["\']?\s*>'
    r'\s*<table[^>]*><tr><td[^>]*><font[^>]*>(.*?)</font></td>\s*<td[^>]*align="right"',
    re.IGNORECASE | re.DOTALL,
)
KEYWORD_LINK_RE = re.compile(r">([^<]+)</a>")
BUYING_SELLING_SPLIT_RE = re.compile(
    r"We are regularly\s+<[Bb]>((?:Selling)|(?:Buying))</[Bb]>",
    re.IGNORECASE,
)


def _strip_tags(html: str) -> str:
    text = re.sub(r"<br\s*/?>", "\n", html, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    return unescape(re.sub(r"[ \t]+", " ", text)).strip()


def _first_line_html(html: str) -> str:
    """Keep only content before the first line break (drops sidebar link blocks)."""
    br = re.search(r"<br\s*/?>", html, flags=re.IGNORECASE)
    if br:
        return html[: br.start()]
    return html


def _extract_keywords(html_fragment: str) -> str:
    keywords = [unescape(k.strip()) for k in KEYWORD_LINK_RE.findall(html_fragment)]
    return "; ".join(keywords)


def _parse_location(raw: str) -> tuple[str, str, str]:
    text = _strip_tags(_first_line_html(raw))
    if " - " in text:
        country, region = text.split(" - ", 1)
        return region.strip(), "", country.strip()
    return "", "", text.strip()


def _extract_intro_block(html: str) -> str:
    desc_m = DESC_BLOCK_RE.search(html)
    if desc_m:
        return desc_m.group(1)
    return ""


def _split_intro_text(block: str) -> str:
    parts = BUYING_SELLING_SPLIT_RE.split(block, maxsplit=1)
    return parts[0]


def _extract_description(html: str) -> str:
    block = _extract_intro_block(html)
    if block:
        desc = _strip_tags(_split_intro_text(block))
        if desc:
            return desc

    meta_m = META_DESC_RE.search(html)
    if meta_m:
        desc = unescape(meta_m.group(1).strip())
        for suffix in (" - UK B2B Marketplace", " - B2B Marketplace"):
            if desc.endswith(suffix):
                desc = desc[: -len(suffix)].strip()
        if desc:
            return desc
    return ""


def _extract_inline_products(block: str) -> list[str]:
    bullets = re.findall(r"\*\s*([^\n<]+)", block)
    return [unescape(b.strip()) for b in bullets if b.strip()]


def parse_profile(html: str, company_id: str, profile_url: str) -> dict[str, Any]:
    title_m = TITLE_NAME_RE.search(html)
    company_name = ""
    if title_m:
        title = unescape(title_m.group(1))
        company_name = title.split("---")[0].strip()

    intro_block = _extract_intro_block(html)
    description = _extract_description(html)
    inline_products = _extract_inline_products(intro_block) if intro_block else []
    product_list = "; ".join(inline_products)

    selling_keywords = ""
    sell_m = SELLING_RE.search(html)
    if sell_m:
        selling_keywords = _extract_keywords(sell_m.group(1))

    buying_keywords = ""
    buy_m = BUYING_RE.search(html)
    if buy_m:
        buying_keywords = _extract_keywords(buy_m.group(1))

    fields: dict[str, str] = {}
    for m in LABEL_VALUE_RE.finditer(html):
        label = m.group(1).lower()
        raw_value = m.group(2)
        if label == "location":
            value = _strip_tags(_first_line_html(raw_value))
        elif label == "primary business type(s)":
            value = _strip_tags(_first_line_html(raw_value))
        else:
            value = _strip_tags(raw_value)
        fields[label] = value

    main_city, main_state, main_country = _parse_location(fields.get("location", ""))

    member_status = ""
    ms = MEMBER_STATUS_RE.search(html)
    if ms:
        member_status = ms.group(1).strip()

    trade_leads = 0
    tl = TRADE_LEADS_RE.search(html)
    if tl:
        trade_leads = int(tl.group(1))

    products = 0
    pr = PRODUCTS_RE.search(html)
    if pr:
        products = int(pr.group(1))

    return {
        "company_id": company_id,
        "company_name": company_name or fields.get("contact person", ""),
        "profile_url": profile_url,
        "description": description[:8000] if description else "",
        "website_url": None,
        "logo_url": None,
        "phone": None,
        "email": None,
        "main_city": main_city,
        "main_state": main_state,
        "main_country": main_country,
        "contact_person": fields.get("contact person", ""),
        "job_title": fields.get("job title", ""),
        "member_status": member_status,
        "trade_leads_count": trade_leads,
        "products_count": products,
        "classification": fields.get("classification(s)", ""),
        "company_type": fields.get("primary business type(s)", ""),
        "selling_keywords": selling_keywords,
        "buying_keywords": buying_keywords,
        "product_list": product_list,
        "data_source": "tradeholding.net",
    }
