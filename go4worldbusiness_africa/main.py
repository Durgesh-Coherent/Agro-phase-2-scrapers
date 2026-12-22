#!/usr/bin/env python3
"""CLI entry point for the go4worldbusiness Africa scraper.

Example:
    python main.py --country nigeria --workers 10
    python main.py --country egypt --workers 20 --max-keywords 5
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

import config
from scraper import Go4WorldScraper


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Scrape go4worldbusiness.com for agri suppliers.")
    parser.add_argument(
        "--country",
        required=True,
        choices=sorted(config.COUNTRY_SLUGS.keys()),
        help="Target country.",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=config.DEFAULT_WORKERS,
        help=f"Number of parallel workers (default: {config.DEFAULT_WORKERS}).",
    )
    parser.add_argument(
        "--max-keywords",
        type=int,
        default=None,
        help="Limit number of keywords processed (for smoke testing).",
    )
    parser.add_argument(
        "--keywords-file",
        type=Path,
        default=None,
        help="Use a different keywords CSV instead of the default master list.",
    )
    parser.add_argument(
        "--new-output",
        metavar="LABEL",
        default=None,
        help=(
            "Run into a separate progress/output file (progress/<country>_<LABEL>.json, "
            "output/<country>_<LABEL>.csv). Companies already found by the main run are "
            "skipped automatically, so only genuinely new companies get saved here. "
            "Combine with --include-known to capture every match instead."
        ),
    )
    parser.add_argument(
        "--include-known",
        action="store_true",
        help=(
            "Only meaningful with --new-output. Capture every company matching the new "
            "keywords into the new output file, even ones already in the main dataset "
            "(instead of skipping already-known companies)."
        ),
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    log_suffix = f"_{args.new_output}" if args.new_output else ""
    log_file = Path(__file__).parent / f"{args.country}{log_suffix}.log"

    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.INFO)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.WARNING)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[file_handler, console_handler],
    )

    scraper = Go4WorldScraper(
        country=args.country,
        workers=args.workers,
        keywords_file=args.keywords_file,
        output_label=args.new_output,
        skip_known=not args.include_known,
    )
    scraper.run(max_keywords=args.max_keywords)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
