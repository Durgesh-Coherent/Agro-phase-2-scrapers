# TradeHolding Agri Company Scraper

B2B company scraper for [TradeHolding.net](https://www.tradeholding.net), built for
the **GrowIQX** agriculture-domain dataset. Based on the original nutraceutical
TradeHolding scraper's architecture, reworked for agri keywords, 22 countries,
and GrowIQX's required company-record fields (category, role, source, evidence).

This is a standalone project — it does not read or write anything in the
original scraper's folder.

## Setup

```bash
pip install -r requirements.txt
playwright install chromium
```

## Countries (22)

```bash
python -m src.cli countries
```

ASIA: India, UAE, Saudi Arabia, Kuwait, Oman, Qatar, Bahrain, China, Japan,
South Korea, Singapore.
EUROPE: Germany, France, UK, Italy, Spain, Denmark, Norway, Sweden, Belgium,
Netherlands, Luxembourg.

## Keywords

`agri_keywords_master_v2.csv` — 1,505 keywords across two groups
(`product_goods`, `service_institution`), each tagged with a `Priority`
(1 = higher value, 2 = lower) and an `Entities` category label from the
GrowIQX 63-category taxonomy.

`entity_role_map.csv` — maps each of those 63 categories to
Manufacturer / Distributor / Buyer-operator / Service-advisory flags. Every
scraped company is auto-tagged with these roles based on the keyword category
that found it (see `src/entity_roles.py`).

## Pilot run (one country, 5 keywords per group)

```bash
py -m src.cli search --country "India" --search-term-limit 5 --show-browser
```

Wait for the real homepage to load, press **ENTER**. Cookies save to
`data/browser_state_{country_slug}.json` (per-country, see below).

## Full run

```bash
python -m src.cli search --country "India"
```

## Run priority-1 keywords first (recommended)

With 1,505 keywords x 22 countries (~33k combos total), a full run is a lot of
work. Priority-1 keywords are the higher-value categories — run those first,
everywhere, before spending time on priority-2:

```bash
python -m src.cli search --country "India" --priority 1
python -m src.cli search --country "India" --priority 2
```

(Keyword ordering already defaults to priority 1 before 2 even without this
flag — the flag just lets you stop after priority 1 across every country
before starting priority 2.)

## Run multiple countries in parallel

Each country uses its own browser session and its own SQLite DB, so countries
are safe to scrape concurrently:

```bash
py run_all_countries.py --countries "India,Germany,China" --concurrency 3
py run_all_countries.py --all --concurrency 3 --priority 1
```

`--concurrency` controls how many countries run at once (default 3). Keep this
modest — each country still needs `--show-browser` once to warm up cookies
before it can run headless.

## Other useful commands

```bash
python -m src.cli progress --country "India"
python -m src.cli search --country "China" --max-combos 10
python -m src.cli search --country "Japan" --entity-group service_institution
```

## Output

Per country:

- `data/{continent}/{slug}_agri_catalog.db` — SQLite (source of truth, resumable)
- `output/{continent}/{slug}_agri_catalog_search_results.csv`
- `output/{continent}/{slug}_agri_catalog_companies_unique.csv`
- `output/{continent}/{slug}_agri_catalog_company_profiles.csv`
- `logs/{continent}/{slug}_agri_catalog_progress.log`

`company_profiles.csv` includes the GrowIQX fields: `category`, `role_tags`
(+ boolean flags), `source_platform`, `source_url`, `evidence_level`, plus a
`product_list_detailed` JSON column (product name + product_id + product_url,
not just names).

## What's different from the original scraper (and why)

- **Per-country cookies** (`data/browser_state_{slug}.json` instead of one
  shared file) — required so countries can run in parallel without two
  browser sessions racing to write the same cookie file.
- **Priority-aware keyword ordering** — the keyword CSV's `Priority` column
  drives scrape order, so the most important categories finish first even if
  a run is interrupted or time-boxed.
- **Category + role tagging** — every company is tagged with the taxonomy
  category and Manufacturer/Distributor/Buyer-operator/Service-advisory role
  flags via `entity_role_map.csv`, matching GrowIQX's required schema
  automatically instead of needing manual tagging later.
- **Source/evidence fields** — `source_platform`, `source_url`, `evidence_level`
  are stamped on every record per the GrowIQX data brief.
- **Richer product data** — product showroom scraping now also captures each
  product's ID and URL (`product_list_detailed`), not just its name.
- **Parallel country runner** (`run_all_countries.py`) — cuts wall-clock time
  for the 22-country, 1,505-keyword keyword set.

## Notes

- **No login** — public profile fields only (phone/email require member login).
- **Resume** — re-run the same command; completed keyword combos are skipped.
- **Ctrl+C** — saves progress and exports CSV before exit.
- Search uses **Exact Phrase** mode by default (`config/settings.yaml`) since
  agri keyword phrases are precise multi-word business-type terms.
- TradeHolding may return **HTTP 403** to automated/datacenter IPs. If scraping
  fails, run with `--show-browser` from a residential network. Delete the
  relevant `data/browser_state_{slug}.json` and retry if a session gets stuck.
