import csv
import json
import time
import random
import os
import sys
import re
from urllib.parse import quote
from datetime import datetime

import requests
from bs4 import BeautifulSoup

try:
    from playwright.sync_api import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:
    HAS_PLAYWRIGHT = False

BASE_URL = "https://www.egyptyello.com"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_FILE = os.path.join(SCRIPT_DIR, "0. ALL ENTITIES - List 1 (Master).csv")
OUTPUT_FILE = os.path.join(SCRIPT_DIR, "egyptyello_results.csv")
PROGRESS_FILE = os.path.join(SCRIPT_DIR, "progress.json")
COOKIES_FILE = os.path.join(SCRIPT_DIR, "cookies.json")
COMPANY_CACHE_FILE = os.path.join(SCRIPT_DIR, "company_cache.json")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
    "Referer": "https://www.egyptyello.com/",
}

OUTPUT_COLUMNS = [
    "Search Term",
    "Entity",
    "Category",
    "Entity #",
    "Sub-group",
    "Company Name",
    "Address",
    "Contact Number",
    "Mobile Phone",
    "Fax",
    "Website",
    "Email",
    "Working Hours",
    "Contact Person",
    "Company Manager",
    "Establishment Year",
    "Employees",
    "Verified",
    "Years With Us",
    "Years In Business",
    "Products & Services",
    "Listed Categories",
    "Company URL",
]


# ── Cookie management ──────────────────────────────────────────────────────────

def get_cookies_via_browser():
    if not HAS_PLAYWRIGHT:
        print("[!] Playwright not available — skipping browser cookie grab")
        return []
    print("[*] Launching browser to get Cloudflare cookies...")
    print("[*] A Chrome window will open — do NOT close it manually.")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, args=["--disable-blink-features=AutomationControlled"])
        context = browser.new_context(user_agent=HEADERS["User-Agent"])
        page = context.new_page()
        page.goto(BASE_URL, wait_until="domcontentloaded", timeout=30000)
        print("[*] Waiting 10s for Cloudflare...")
        time.sleep(10)
        page.goto(f"{BASE_URL}/companies/seeds", wait_until="domcontentloaded", timeout=30000)
        time.sleep(5)
        cookies = context.cookies()
        browser.close()
    with open(COOKIES_FILE, "w", encoding="utf-8") as f:
        json.dump(cookies, f, indent=2)
    print(f"[+] Saved {len(cookies)} cookies")
    return cookies


def create_simple_session():
    """Create a session with just browser headers — no Playwright needed."""
    session = requests.Session()
    session.headers.update(HEADERS)
    # Make an initial request to get server cookies (PHPSESSID etc.)
    print("[*] Making initial request to get session cookies...")
    resp = session.get(BASE_URL, timeout=30)
    print(f"[*] Homepage status: {resp.status_code}, cookies: {list(session.cookies.keys())}")
    return session


def load_cookies():
    if os.path.exists(COOKIES_FILE):
        with open(COOKIES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


def create_session(cookies):
    session = requests.Session()
    session.headers.update(HEADERS)
    for c in cookies:
        session.cookies.set(c["name"], c["value"], domain=c.get("domain", ""), path=c.get("path", "/"))
    return session


def test_session(session):
    try:
        resp = session.get(f"{BASE_URL}/companies/seeds", timeout=30)
        print(f"    Test page status: {resp.status_code}, length: {len(resp.text)}")
        has_companies = "company" in resp.text.lower() and "div" in resp.text.lower()
        has_listings = "Eldawlia" in resp.text or "company_header" in resp.text
        print(f"    Has company content: {has_companies}, Has listings: {has_listings}")
        if resp.status_code == 200 and (has_companies or has_listings):
            return True
    except Exception as e:
        print(f"    Test error: {e}")
    return False


# ── CSV / progress helpers ─────────────────────────────────────────────────────

def read_keywords_csv():
    keywords = []
    with open(CSV_FILE, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            keywords.append({
                "category": row.get("Category", "").strip(),
                "entity_num": row.get("Entity #", "").strip(),
                "entity": row.get("Entity", "").strip(),
                "sub_group": row.get("Sub-group", "").strip(),
                "search_term": row.get("Search Term", "").strip(),
            })
    return keywords


def load_progress():
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"completed_indices": []}


def save_progress(progress):
    with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
        json.dump(progress, f)


def load_company_cache():
    if os.path.exists(COMPANY_CACHE_FILE):
        with open(COMPANY_CACHE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_company_cache(cache):
    with open(COMPANY_CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False)


def append_to_csv(row_dict):
    write_header = not os.path.exists(OUTPUT_FILE) or os.path.getsize(OUTPUT_FILE) == 0
    with open(OUTPUT_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=OUTPUT_COLUMNS, extrasaction="ignore")
        if write_header:
            writer.writeheader()
        writer.writerow(row_dict)


# ── Search results page parser ─────────────────────────────────────────────────

def build_search_url(search_term, page=1):
    encoded = quote(search_term, safe="")
    url = f"{BASE_URL}/companies/{encoded}"
    if page > 1:
        url += f"?page={page}"
    return url


def get_last_page_number(soup):
    pages = soup.select("div.pages a, span.pages a, nav.pages a")
    if not pages:
        all_links = soup.select("a[href*='page=']")
        pages = all_links

    max_page = 1
    for link in pages:
        href = link.get("href", "")
        match = re.search(r'page=(\d+)', href)
        if match:
            page_num = int(match.group(1))
            if page_num > max_page:
                max_page = page_num
        text = link.get_text(strip=True)
        if text.isdigit():
            num = int(text)
            if num > max_page:
                max_page = num
    return max_page


def search_keyword(session, search_term):
    all_company_urls = []
    page = 1

    while True:
        url = build_search_url(search_term, page)
        try:
            resp = session.get(url, timeout=30)
            if resp.status_code != 200:
                print(f"    HTTP {resp.status_code} for page {page}")
                break

            soup = BeautifulSoup(resp.text, "html.parser")

            companies = soup.select("div.company h3 a")
            if not companies:
                if page == 1:
                    print(f"    No results for '{search_term}'")
                break

            for a_tag in companies:
                href = a_tag.get("href", "")
                if href.startswith("/company/"):
                    full_url = BASE_URL + href
                    if full_url not in all_company_urls:
                        all_company_urls.append(full_url)

            if page == 1:
                last_page = get_last_page_number(soup)
                count_el = soup.select_one("h2.pages_h2 strong")
                total = count_el.get_text(strip=True) if count_el else "?"
                print(f"    Found {total} companies across {last_page} page(s)")
            else:
                last_page = get_last_page_number(soup)

            if page >= last_page:
                break

            page += 1
            time.sleep(random.uniform(1.0, 2.0))

        except Exception as e:
            print(f"    Error on page {page}: {e}")
            break

    return all_company_urls


# ── Company detail page parser ─────────────────────────────────────────────────

def parse_company_page(session, company_url):
    try:
        resp = session.get(company_url, timeout=30)
        if resp.status_code != 200:
            print(f"      HTTP {resp.status_code}")
            return None

        soup = BeautifulSoup(resp.text, "html.parser")
        data = {col: "" for col in OUTPUT_COLUMNS}

        # Company name
        el = soup.select_one("#company_name")
        if el:
            data["Company Name"] = el.get_text(strip=True)

        # Address
        el = soup.select_one("#company_address")
        if el:
            data["Address"] = el.get_text(strip=True)

        # Info blocks (label → value)
        for block in soup.select("#company_item div.info, div.extra_info div.info"):
            label_el = block.select_one("div.label")
            if not label_el:
                continue
            label = label_el.get_text(strip=True)

            if label == "Contact number":
                a = block.select_one("a[href^='tel:']")
                if a:
                    data["Contact Number"] = a.get_text(strip=True)

            elif label == "Mobile phone":
                a = block.select_one("a[href^='tel:']")
                if a:
                    data["Mobile Phone"] = a.get_text(strip=True)

            elif label == "Fax":
                text_el = block.select_one("div.text")
                if text_el:
                    data["Fax"] = text_el.get_text(strip=True)

            elif label == "Website address":
                a = block.select_one("div.text a")
                if a:
                    data["Website"] = a.get_text(strip=True)

            elif label == "E-mail address":
                text_el = block.select_one("div.text")
                if text_el:
                    enquiry_btn = text_el.select_one("a.act_button")
                    if not enquiry_btn:
                        data["Email"] = text_el.get_text(strip=True)

            elif label == "Contact Person":
                raw = block.get_text(strip=True)
                data["Contact Person"] = raw.replace("Contact Person", "", 1).strip()

            elif label == "Company manager":
                raw = block.get_text(strip=True)
                data["Company Manager"] = raw.replace("Company manager", "", 1).strip()

            elif label == "Establishment year":
                raw = block.get_text(strip=True)
                data["Establishment Year"] = raw.replace("Establishment year", "", 1).strip()

            elif label == "Employees":
                raw = block.get_text(strip=True)
                data["Employees"] = raw.replace("Employees", "", 1).strip()

        # Working hours
        hours_el = soup.select_one("#open_hours")
        if hours_el:
            items = [li.get_text(strip=True) for li in hours_el.select("li")]
            data["Working Hours"] = " | ".join(items)

        # Badges (Verified, Years)
        for mark in soup.select("div.cmp_marks li div.vvv"):
            text = mark.get_text(" ", strip=True)
            if "Verified" in text:
                data["Verified"] = "Yes"
            elif "With Us" in text:
                i_el = mark.select_one("i")
                if i_el:
                    data["Years With Us"] = i_el.get_text(strip=True)
            elif "business" in text.lower():
                i_el = mark.select_one("i")
                if i_el:
                    data["Years In Business"] = i_el.get_text(strip=True)

        # Categories / tags
        tags = soup.select("div.tags.profile_tags a")
        if tags:
            data["Listed Categories"] = " | ".join(t.get_text(strip=True) for t in tags)

        # Products & Services
        products = []
        for h2 in soup.select("h2"):
            if "Products" in h2.get_text():
                container = h2.find_next_sibling()
                if container:
                    for item in container.select("h3, h4, strong, a"):
                        name = item.get_text(strip=True)
                        if name and name not in products:
                            products.append(name)
                break
        data["Products & Services"] = " | ".join(products)

        data["Company URL"] = company_url
        return data

    except Exception as e:
        print(f"      Error: {e}")
        return None


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    test_mode = "--test" in sys.argv
    test_limit = 5

    print("=" * 60)
    print("  EgyptYello.com Scraper")
    if test_mode:
        print(f"  *** TEST MODE — first {test_limit} keywords only ***")
    print("=" * 60)

    # Step 1: Try simple requests first, fall back to browser cookies
    cookies = load_cookies()
    if cookies:
        print("[*] Loaded existing cookies")
        session = create_session(cookies)
        if test_session(session):
            print("[+] Session is valid")
        else:
            print("[!] Saved cookies expired")
            cookies = None

    if not cookies:
        print("[*] Trying simple requests session (no browser)...")
        session = create_simple_session()
        if test_session(session):
            print("[+] Simple session works! No browser needed.")
        else:
            # Debug: show what we actually got
            print("[!] Simple session test failed. Checking response content...")
            try:
                resp = session.get(f"{BASE_URL}/companies/seeds", timeout=30)
                print(f"    First 500 chars: {resp.text[:500]}")
            except Exception as e:
                print(f"    Error: {e}")

            print("[!] Launching browser for cookies...")
            cookies = get_cookies_via_browser()
            if not cookies:
                print("[!] Could not get cookies. Exiting.")
                sys.exit(1)
            session = create_session(cookies)
            if not test_session(session):
                print("[!] Still blocked after browser cookies. Exiting.")
                sys.exit(1)

    # Step 2: Read keywords
    keywords = read_keywords_csv()
    print(f"[*] Loaded {len(keywords)} search terms from CSV")

    # Step 3: Load progress and company cache
    progress = load_progress()
    completed_set = set(progress.get("completed_indices", []))
    company_cache = load_company_cache()
    print(f"[*] Resuming — {len(completed_set)} terms already done, {len(company_cache)} companies cached")

    # Step 4: Scrape
    terms_processed = 0
    consecutive_failures = 0
    for i, kw in enumerate(keywords):
        if i in completed_set:
            continue

        search_term = kw["search_term"]
        if not search_term:
            completed_set.add(i)
            continue

        print(f"\n[{i+1}/{len(keywords)}] '{search_term}'  ({kw['entity'][:60]})")

        company_urls = search_keyword(session, search_term)

        if company_urls is None:
            consecutive_failures += 1
            if consecutive_failures >= 5:
                print("\n[!] Too many failures — refreshing cookies...")
                cookies = get_cookies_via_browser()
                session = create_session(cookies)
                consecutive_failures = 0
                continue
        else:
            consecutive_failures = 0

        for j, curl in enumerate(company_urls):
            print(f"    [{j+1}/{len(company_urls)}] {curl.split('/company/')[1][:50]}")

            if curl in company_cache:
                company_data = company_cache[curl]
            else:
                company_data = parse_company_page(session, curl)
                if company_data:
                    cache_copy = {k: v for k, v in company_data.items()
                                  if k not in ("Search Term", "Entity", "Category", "Entity #", "Sub-group")}
                    company_cache[curl] = cache_copy
                time.sleep(random.uniform(1.0, 2.0))

            if company_data:
                row = dict(company_data)
                row["Search Term"] = search_term
                row["Entity"] = kw["entity"]
                row["Category"] = kw["category"]
                row["Entity #"] = kw["entity_num"]
                row["Sub-group"] = kw["sub_group"]
                append_to_csv(row)

        # Save progress every keyword
        completed_set.add(i)
        progress["completed_indices"] = list(completed_set)
        save_progress(progress)
        terms_processed += 1

        # Save company cache every 10 keywords
        if i % 10 == 0:
            save_company_cache(company_cache)

        # Stop early in test mode
        if test_mode and terms_processed >= test_limit:
            print(f"\n[*] Test mode complete — stopped after {test_limit} keywords")
            break

        time.sleep(random.uniform(1.0, 2.5))

    # Final save
    save_company_cache(company_cache)
    print(f"\n{'=' * 60}")
    print(f"  DONE! Results saved to: {OUTPUT_FILE}")
    print(f"  Total terms processed: {len(completed_set)}")
    print(f"  Total companies cached: {len(company_cache)}")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
