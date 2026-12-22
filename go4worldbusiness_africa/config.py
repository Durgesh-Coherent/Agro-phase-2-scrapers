"""Configuration for the go4worldbusiness.com Africa scraper."""

from __future__ import annotations

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

KEYWORDS_FILE = BASE_DIR / "keywords_master.csv"
OUTPUT_DIR = BASE_DIR / "output"
PROGRESS_DIR = BASE_DIR / "progress"

KEYWORDS_SOURCE_FILES = (KEYWORDS_FILE,)

BASE_URL = "https://www.go4worldbusiness.com"
SEARCH_PATH = "/find"

# CLI country name -> site's countryFilter[] slug
COUNTRY_SLUGS: dict[str, str] = {
    "nigeria": "nigeria",
    "egypt": "egypt",
    "algeria": "algeria",
    "south-africa": "south-africa",
    "ethiopia": "ethiopia",
    "tanzania": "tanzania",
    "ivory-coast": "ivory-coast",
    "mali": "mali",
    "ghana": "ghana",
    "gambia": "gambia",
    "uganda": "uganda",
    "guinea-bissau": "guinea-bissau",
    "sudan": "sudan",
}

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)

REQUEST_TIMEOUT = 30.0
MIN_DELAY_SECONDS = 3.0
MAX_DELAY_SECONDS = 6.0
MAX_RETRIES = 3

WAF_BACKOFF_SECONDS = 300.0

CONSECUTIVE_FAILURE_THRESHOLD = 5
LONG_PAUSE_SECONDS = 900.0

MAX_PRODUCTS_PER_COMPANY = 20

MAX_SEARCH_PAGES_PER_KEYWORD = 20

DEFAULT_WORKERS = 3

CSV_COLUMNS = [
    "member_id",
    "company_name",
    "primary_business",
    "established",
    "annual_sales",
    "role",
    "deal_focus",
    "address",
    "city",
    "country",
    "website",
    "contact_person",
    "designation",
    "phone",
    "products",
    "keywords",
    "entity",
    "main_group",
    "profile_url",
]
