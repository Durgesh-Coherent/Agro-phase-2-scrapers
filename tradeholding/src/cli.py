"""CLI entry point for TradeHolding agri-domain company scraper."""

from __future__ import annotations

import argparse
import sys

from src.geo import list_regions
from src.search_phase import reparse_profiles, run_search, show_progress


def _build_parser() -> argparse.ArgumentParser:
    regions = ", ".join(r.name for r in list_regions())
    parser = argparse.ArgumentParser(
        description="TradeHolding.net B2B company scraper for the agriculture domain (search + profile in one pass)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    search = sub.add_parser("search", help="Run search + profile scrape for a region (country or continent)")
    search.add_argument(
        "--country",
        required=True,
        help=f"Target region (country or continent). Options: {regions}",
    )
    search.add_argument("--mode", default="discovery", help="Run mode (default: discovery)")
    search.add_argument("--entity-group", help="Limit to one entity group (product_goods, service_institution)")
    search.add_argument(
        "--priority",
        type=int,
        choices=[1, 2],
        help="Limit to one priority tier (1 runs first by default; 2 = lower priority)",
    )
    search.add_argument(
        "--search-term-limit",
        type=int,
        help="Max keywords per entity group (pilot: 5)",
    )
    search.add_argument("--max-combos", type=int, help="Stop after N keyword combos")
    search.add_argument("--force-rerun", action="store_true", help="Redo completed combos")
    search.add_argument(
        "--show-browser",
        action="store_true",
        help="Show browser; press ENTER after homepage loads to save cookies (Option A)",
    )

    progress = sub.add_parser("progress", help="Show scrape progress for a region")
    progress.add_argument("--country", required=True, help="Region name")
    progress.add_argument("--mode", default="discovery", help="Run mode (unused)")
    progress.add_argument(
        "--priority",
        type=int,
        choices=[1, 2],
        help="Check priority-2 progress (data/priority2/...) instead of priority-1",
    )

    reparse = sub.add_parser(
        "reparse-profiles",
        help="Re-parse saved profile HTML to fix description/location fields",
    )
    reparse.add_argument("--country", required=True, help="Region name")
    reparse.add_argument(
        "--fetch-products",
        action="store_true",
        help="Also fetch product showroom pages for companies with products",
    )
    reparse.add_argument(
        "--show-browser",
        action="store_true",
        help="Show browser when fetching products (requires VPN/cookies)",
    )

    regions_cmd = sub.add_parser("regions", help="List available regions (countries and continents)")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "regions":
        for r in list_regions():
            print(f"  {r.name} (type={r.region_type}, continent={r.continent})")
        return 0

    if args.command == "progress":
        show_progress(args.country, priority=args.priority)
        return 0

    if args.command == "reparse-profiles":
        reparse_profiles(
            args.country,
            fetch_products=args.fetch_products,
            show_browser=args.show_browser,
        )
        return 0

    if args.command == "search":
        run_search(
            args.country,
            entity_group=args.entity_group,
            search_term_limit=args.search_term_limit,
            max_combos=args.max_combos,
            priority=args.priority,
            force_rerun=args.force_rerun,
            show_browser=args.show_browser,
        )
        return 0

    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
