#!/usr/bin/env python3
"""CLI script to collect travel data from Apify actors."""

import argparse
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.data_collection.tripadvisor import collect_all, collect_destination, DESTINATIONS


def main():
    parser = argparse.ArgumentParser(description="Collect travel data from Apify")
    parser.add_argument(
        "destinations",
        nargs="*",
        help=f"Destination keys to collect. Available: {', '.join(DESTINATIONS.keys())}",
    )
    parser.add_argument("--all", action="store_true", help="Collect all destinations")
    parser.add_argument("--list", action="store_true", help="List available destinations")

    args = parser.parse_args()

    if args.list:
        for key, info in DESTINATIONS.items():
            print(f"  {key:20s} → {info['name_ko']} ({info['query']})")
        return

    if args.all:
        results = collect_all()
    elif args.destinations:
        results = collect_all(args.destinations)
    else:
        parser.print_help()
        return

    print("\n=== Collection Summary ===")
    for key, result in results.items():
        print(f"  {key}: {result}")


if __name__ == "__main__":
    main()
