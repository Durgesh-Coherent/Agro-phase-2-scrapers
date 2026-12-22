"""Run `search` for multiple countries in parallel subprocesses.

Each country uses its own BrowserSession and its own SQLite DB (data/{continent}/
{slug}_agri_catalog.db), so countries are fully independent and safe to run
concurrently. This does NOT run multiple keyword searches for the *same*
country at once (that stays sequential inside src/search_phase.py).

With 1,505 keywords x 22 countries there are ~33k keyword combos in total, so
running countries sequentially in one process would take a very long time.
A small concurrency limit here (default 3) cuts wall-clock time substantially
while staying polite to TradeHolding (each country still applies its own
random request delays and retry/backoff).

Usage:
    py run_all_countries.py --countries "India,Germany,China" --concurrency 3
    py run_all_countries.py --all --concurrency 3 --priority 1
    py run_all_countries.py --all --concurrency 2 --search-term-limit 5   # pilot
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from src.geo import list_countries

ROOT = Path(__file__).resolve().parent


def _run_one(country: str, extra_args: list[str]) -> tuple[str, int]:
    cmd = [sys.executable, "-m", "src.cli", "search", "--country", country, *extra_args]
    print(f"[start] {country}: {' '.join(cmd)}")
    proc = subprocess.run(cmd, cwd=ROOT)
    print(f"[done]  {country}: exit={proc.returncode}")
    return country, proc.returncode


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the TradeHolding scraper for several countries in parallel")
    parser.add_argument("--countries", help="Comma-separated country names")
    parser.add_argument("--all", action="store_true", help="Run every country in geo_registry.yaml")
    parser.add_argument("--concurrency", type=int, default=3, help="Max countries scraped at once (default 3)")
    parser.add_argument("--stagger-seconds", type=float, default=15.0, help="Delay between launching each subprocess")
    parser.add_argument("--priority", type=int, choices=[1, 2], help="Forwarded to each country's search command")
    parser.add_argument("--entity-group", help="Forwarded to each country's search command")
    parser.add_argument("--search-term-limit", type=int, help="Forwarded to each country's search command")
    parser.add_argument("--max-combos", type=int, help="Forwarded to each country's search command")
    parser.add_argument("--force-rerun", action="store_true", help="Forwarded to each country's search command")
    args = parser.parse_args(argv)

    if args.all:
        countries = [c.name for c in list_countries()]
    elif args.countries:
        countries = [c.strip() for c in args.countries.split(",") if c.strip()]
    else:
        parser.error("Pass --countries \"A,B,C\" or --all")
        return 1

    extra_args: list[str] = []
    if args.priority is not None:
        extra_args += ["--priority", str(args.priority)]
    if args.entity_group:
        extra_args += ["--entity-group", args.entity_group]
    if args.search_term_limit is not None:
        extra_args += ["--search-term-limit", str(args.search_term_limit)]
    if args.max_combos is not None:
        extra_args += ["--max-combos", str(args.max_combos)]
    if args.force_rerun:
        extra_args += ["--force-rerun"]

    print(f"Running {len(countries)} countries with concurrency={args.concurrency}: {', '.join(countries)}")

    results: list[tuple[str, int]] = []
    with ThreadPoolExecutor(max_workers=args.concurrency) as pool:
        futures = []
        for country in countries:
            futures.append(pool.submit(_run_one, country, extra_args))
            time.sleep(args.stagger_seconds)
        for fut in futures:
            results.append(fut.result())

    failed = [c for c, code in results if code != 0]
    if failed:
        print(f"\nCountries that exited non-zero: {', '.join(failed)}")
        return 1
    print("\nAll countries finished.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
