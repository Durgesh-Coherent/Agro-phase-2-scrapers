import csv
import json
import time
import random
import os
import sys
import re

import requests
from bs4 import BeautifulSoup

SITE = "https://www.yellosa.co.za"
AMP_BASE = "https://www-yellosa-co-za.cdn.ampproject.org/c/s/www.yellosa.co.za"

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_FILE = os.path.join(SCRIPT_DIR, "0. ALL ENTITIES - List 1 (Master).csv")
OUTPUT_FILE = os.path.join(SCRIPT_DIR, "yellosa_results.csv")
PROGRESS_FILE = os.path.join(SCRIPT_DIR, "progress.json")
COMPANY_CACHE_FILE = os.path.join(SCRIPT_DIR, "company_cache.json")
DEBUG_DIR = os.path.join(SCRIPT_DIR, "debug_html")

MIN_DELAY = 0.3
MAX_DELAY = 0.8

HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}

OUTPUT_COLUMNS = [
    "Search Term",
    "Entity",
    "Category",
    "Entity #",
    "Sub-group",
    "Company Name",
    "Address",
    "City",
    "Province",
    "Contact Number",
    "Mobile Phone",
    "Fax",
    "Website",
    "Working Hours",
    "Contact Person",
    "Company Manager",
    "Establishment Year",
    "Employees",
    "Registration Code",
    "VAT Registration",
    "Verified",
    "Years With Us",
    "Years In Business",
    "Company Description",
    "Products & Services",
    "Listed Categories",
    "Company URL",
]


# ── CSV / progress helpers ─────────────────────────────────────────────────────

def read_keywords_csv():
    keywords = []
    with open(CSV_FILE, "r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            keywords.append({
                "category": row.get("Category", "").strip(),
                "entity_num": row.get("Entity #", "").strip(),
                "entity": row.get("Entity", "").strip(),
                "sub_group": row.get("Sub-group", "").strip(),
                "search_term": row.get("Search Term", "").strip(),
            })
    return keywords


def load_json(path, default):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return default


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)


def append_to_csv(row_dict):
    write_header = not os.path.exists(OUTPUT_FILE) or os.path.getsize(OUTPUT_FILE) == 0
    with open(OUTPUT_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=OUTPUT_COLUMNS, extrasaction="ignore")
        if write_header:
            writer.writeheader()
        writer.writerow(row_dict)


def save_debug(name, html):
    os.makedirs(DEBUG_DIR, exist_ok=True)
    safe = re.sub(r'[^a-zA-Z0-9_-]', '_', name)[:80]
    path = os.path.join(DEBUG_DIR, f"{safe}.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    return path


# ── Fetching via Google AMP CDN (sits outside the site's Cloudflare) ───────────

def amp_url(path):
    """Turn a yellosa path like /companies/seeds into its AMP-CDN mirror URL."""
    sep = "&" if "?" in path else "?"
    return f"{AMP_BASE}{path}{sep}amp=1"


def fetch(session, path, retries=3):
    url = amp_url(path)
    for attempt in range(retries):
        try:
            resp = session.get(url, timeout=40)
            if resp.status_code == 200:
                # The AMP cache answers with a tiny redirect stub for anything
                # Google never cached — that points back behind Cloudflare.
                if "<TITLE>Redirecting</TITLE>" in resp.text:
                    return None
                return resp.text
            if resp.status_code == 404:
                return None
            print(f"      HTTP {resp.status_code} (try {attempt + 1}/{retries})")
        except Exception as e:
            print(f"      {type(e).__name__} (try {attempt + 1}/{retries})")
        time.sleep(2 + attempt * 3)
    return None


def human_delay():
    time.sleep(random.uniform(MIN_DELAY, MAX_DELAY))


# ── Search results page ────────────────────────────────────────────────────────

def slugify(term):
    """'BT cotton seed' -> 'bt-cotton-seed' (the site's keyword URL format)."""
    slug = re.sub(r'[^a-z0-9]+', '-', term.lower())
    return slug.strip('-')


def search_path(search_term, page_num=1):
    path = f"/companies/{slugify(search_term)}"
    if page_num > 1:
        path += f"/{page_num}"
    return path


def get_last_page_number(soup):
    container = soup.select_one("div.pages_container")
    if not container:
        return 1
    max_page = 1
    for link in container.select("a"):
        text = link.get_text(strip=True)
        if text.isdigit():
            max_page = max(max_page, int(text))
        match = re.search(r'/companies/[^/?]+/(\d+)', link.get("href", ""))
        if match:
            max_page = max(max_page, int(match.group(1)))
    return max_page


def extract_company_paths(soup):
    """Return company profile paths (/company/<id>/<slug>) found on a page."""
    paths = []
    for a_tag in soup.select("a[href*='/company/']"):
        href = a_tag.get("href", "")
        match = re.search(r'(/company/\d+/[^/?#"]+)', href)
        if match:
            path = match.group(1)
            if path not in paths:
                paths.append(path)
    return paths


def search_keyword(session, search_term, debug=False):
    all_paths = []
    page_num = 1

    while True:
        html = fetch(session, search_path(search_term, page_num))
        if html is None:
            if page_num == 1:
                print("    No results / page unavailable")
            break

        soup = BeautifulSoup(html, "html.parser")
        paths = extract_company_paths(soup)

        if not paths:
            if page_num == 1:
                print("    No companies found")
                if debug:
                    print(f"    [debug] saved {save_debug('search_' + search_term, html)}")
            break

        for p in paths:
            if p not in all_paths:
                all_paths.append(p)

        last_page = get_last_page_number(soup)
        if page_num == 1:
            count_el = soup.select_one("h2.pages_h2 strong")
            total = count_el.get_text(strip=True) if count_el else "?"
            print(f"    Found {total} companies across {last_page} page(s)")

        if page_num >= last_page:
            break

        page_num += 1
        human_delay()

    return all_paths


# ── Company profile page ───────────────────────────────────────────────────────

SA_PROVINCES = [
    "Gauteng", "Western Cape", "Kwa Zulu Natal", "KwaZulu-Natal",
    "Eastern Cape", "Free State", "Limpopo", "Mpumalanga",
    "North West", "Northern Cape",
]


def strip_label(block, label):
    return block.get_text(strip=True).replace(label, "", 1).strip()


def parse_company(session, path, debug=False):
    html = fetch(session, path)
    if html is None:
        return None

    try:
        soup = BeautifulSoup(html, "html.parser")
        data = {col: "" for col in OUTPUT_COLUMNS}

        el = soup.select_one("#company_name")
        if el:
            data["Company Name"] = el.get_text(strip=True)
        else:
            h1 = soup.select_one("h1")
            if h1:
                data["Company Name"] = h1.get_text(strip=True).split(" - ")[0].strip()

        el = soup.select_one("#company_address")
        if el:
            data["Address"] = el.get_text(strip=True)
            city = el.select_one("b")
            if city:
                data["City"] = city.get_text(strip=True)

        for bc in soup.select("div.tp ul li a"):
            text = bc.get_text(strip=True)
            if text and text != "South Africa":
                data["Province"] = text
                break

        for prov in SA_PROVINCES:
            if prov.lower() in data["Address"].lower():
                data["Province"] = prov
                break

        for block in soup.select("div.info"):
            label_el = block.select_one("div.label")
            if not label_el:
                continue
            label = label_el.get_text(strip=True)

            if label == "Contact number":
                a = block.select_one("a[href^='tel:']")
                data["Contact Number"] = a.get_text(strip=True) if a else strip_label(block, label)

            elif label == "Mobile phone":
                a = block.select_one("a[href^='tel:']")
                data["Mobile Phone"] = a.get_text(strip=True) if a else strip_label(block, label)

            elif label == "Fax":
                text_el = block.select_one("div.text")
                data["Fax"] = text_el.get_text(strip=True) if text_el else strip_label(block, label)

            elif label == "Website address":
                a = block.select_one("div.text a")
                if a:
                    data["Website"] = a.get_text(strip=True)

            elif label == "Contact Person":
                data["Contact Person"] = strip_label(block, label)

            elif label == "Company manager":
                data["Company Manager"] = strip_label(block, label)

            elif label == "Establishment year":
                data["Establishment Year"] = strip_label(block, label)

            elif label == "Employees":
                data["Employees"] = strip_label(block, label)

            elif label == "Registration code":
                data["Registration Code"] = strip_label(block, label)

            elif label == "VAT registration":
                data["VAT Registration"] = strip_label(block, label)

            elif label == "Company description":
                text_el = block.select_one("div.text.desc")
                if text_el:
                    more = text_el.select_one("details.more_desc summary")
                    if more:
                        more.decompose()
                    data["Company Description"] = text_el.get_text(" ", strip=True)

        hours_el = soup.select_one("#open_hours")
        if hours_el:
            data["Working Hours"] = " | ".join(
                li.get_text(strip=True) for li in hours_el.select("li"))

        for mark in soup.select("div.cmp_marks div.vvv"):
            text = mark.get_text(" ", strip=True)
            i_el = mark.select_one("i")
            if "Verified" in text:
                data["Verified"] = "Yes"
            elif "With Us" in text and i_el:
                data["Years With Us"] = i_el.get_text(strip=True)
            elif "business" in text.lower() and i_el:
                data["Years In Business"] = i_el.get_text(strip=True)

        tags = soup.select("div.tags.profile_tags a")
        if tags:
            data["Listed Categories"] = " | ".join(t.get_text(strip=True) for t in tags)

        products = []
        for prod in soup.select("section.profile_cards li"):
            name_el = prod.select_one("span.product_name")
            if not name_el:
                continue
            name = name_el.get_text(strip=True)
            desc_el = prod.select_one("span.profile_product_full")
            if desc_el:
                desc = desc_el.get_text(strip=True)
                price_el = prod.select_one("span.profile_product_price")
                if price_el:
                    price = price_el.get_text(strip=True)
                    desc = desc.replace(price, "").strip()
                    name = f"{name} ({price})"
                if desc:
                    name = f"{name}: {desc}"
            products.append(name)
        data["Products & Services"] = " | ".join(products)

        data["Company URL"] = SITE + path

        if not data["Company Name"] and debug:
            print(f"      [debug] nothing parsed, saved {save_debug(path, html)}")

        return data

    except Exception as e:
        print(f"      Parse error: {e}")
        return None


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    test_mode = "--test" in sys.argv
    debug = "--debug" in sys.argv
    test_limit = 2
    for arg in sys.argv:
        if arg.startswith("--limit="):
            test_limit = int(arg.split("=")[1])

    print("=" * 62)
    print("  YelloSA Scraper — AMP CDN mode (no browser, no captcha)")
    if test_mode:
        print(f"  *** TEST MODE — first {test_limit} keywords ***")
    print("=" * 62)

    session = requests.Session()
    session.headers.update(HEADERS)

    print("[*] Checking AMP CDN access...")
    probe = fetch(session, "/companies/seeds")
    if not probe or "data-cmpid" not in probe:
        print("[!] AMP CDN not returning listings. Aborting.")
        if probe and debug:
            print(f"    [debug] saved {save_debug('probe', probe)}")
        sys.exit(1)
    print("[+] AMP CDN reachable\n")

    keywords = read_keywords_csv()
    print(f"[*] Loaded {len(keywords)} search terms")

    progress = load_json(PROGRESS_FILE, {"completed_indices": []})
    completed = set(progress.get("completed_indices", []))
    cache = load_json(COMPANY_CACHE_FILE, {})
    print(f"[*] {len(completed)} terms done, {len(cache)} companies cached\n")

    processed = 0
    rows_written = 0
    hits = 0
    searched_slugs = {}
    started = time.time()
    try:
        for i, kw in enumerate(keywords):
            if i in completed:
                continue

            term = kw["search_term"]
            if not term:
                completed.add(i)
                continue

            print(f"[{i+1}/{len(keywords)}] '{term}'  ({kw['entity'][:50]})")

            # The CSV repeats terms across entities — only search each slug once.
            slug = slugify(term)
            if slug in searched_slugs:
                paths = searched_slugs[slug]
                print(f"    (repeat of earlier search — {len(paths)} companies)")
            else:
                paths = search_keyword(session, term, debug)
                searched_slugs[slug] = paths
            if paths:
                hits += 1

            for j, path in enumerate(paths):
                print(f"    [{j+1}/{len(paths)}] {path[9:57]}")

                if path in cache:
                    company = cache[path]
                else:
                    company = parse_company(session, path, debug)
                    if company:
                        cache[path] = {
                            k: v for k, v in company.items()
                            if k not in ("Search Term", "Entity", "Category",
                                         "Entity #", "Sub-group")
                        }
                    human_delay()

                if company:
                    row = dict(company)
                    row["Search Term"] = term
                    row["Entity"] = kw["entity"]
                    row["Category"] = kw["category"]
                    row["Entity #"] = kw["entity_num"]
                    row["Sub-group"] = kw["sub_group"]
                    append_to_csv(row)
                    rows_written += 1

            completed.add(i)
            processed += 1

            if processed % 25 == 0:
                save_json(PROGRESS_FILE, {"completed_indices": sorted(completed)})
                save_json(COMPANY_CACHE_FILE, cache)
                elapsed = time.time() - started
                rate = processed / elapsed
                left = (len(keywords) - len(completed)) / rate if rate else 0
                print(f"\n  >> {len(completed)}/{len(keywords)} terms | {hits} with results "
                      f"| {rows_written} rows | {len(cache)} companies "
                      f"| ETA {left/3600:.1f}h\n")

            if test_mode and processed >= test_limit:
                print(f"\n[*] Test mode done — {test_limit} keywords")
                break

            human_delay()

    except KeyboardInterrupt:
        print("\n[!] Stopped by user — progress saved.")

    finally:
        progress["completed_indices"] = sorted(completed)
        save_json(PROGRESS_FILE, progress)
        save_json(COMPANY_CACHE_FILE, cache)
        print(f"\n{'=' * 62}")
        print(f"  Output           : {OUTPUT_FILE}")
        print(f"  Rows written     : {rows_written}")
        print(f"  Terms this run   : {processed}")
        print(f"  Terms with results: {hits}")
        print(f"  Unique companies : {len(cache)}")
        print(f"  Time             : {(time.time() - started)/3600:.2f}h")
        print(f"{'=' * 62}")


if __name__ == "__main__":
    main()
