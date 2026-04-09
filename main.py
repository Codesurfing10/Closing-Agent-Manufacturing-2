#!/usr/bin/env python3
"""
Main entry point for the Contact Identification Agent.

Usage:
    python main.py --input contacts.json
    python main.py --company '{"name": "Acme Mfg", "industry": "Manufacturing"}' \
                   --contacts '[{"name": "Jane Doe", "title": "VP Procurement"}]'
"""

import argparse
import json
import sys

from agent.identifier import run_identification_pipeline


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Identify key contacts for manufacturing sales closing."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--input",
        metavar="FILE",
        help=(
            "Path to a JSON file containing an object with 'company' and "
            "'contacts' keys."
        ),
    )
    group.add_argument(
        "--company",
        metavar="JSON",
        help="JSON string describing the company (requires --contacts).",
    )
    parser.add_argument(
        "--contacts",
        metavar="JSON",
        help="JSON array of contact objects (used with --company).",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=5,
        metavar="N",
        help="Number of top-priority contacts to surface (default: 5).",
    )
    parser.add_argument(
        "--output",
        metavar="FILE",
        help="Write JSON results to FILE instead of stdout.",
    )
    return parser.parse_args()


def load_input(args: argparse.Namespace):
    if args.input:
        with open(args.input, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        company_data = data["company"]
        contacts_data = data["contacts"]
    else:
        if not args.contacts:
            print("Error: --contacts is required when --company is provided.", file=sys.stderr)
            sys.exit(1)
        company_data = json.loads(args.company)
        contacts_data = json.loads(args.contacts)
    return company_data, contacts_data


def main() -> None:
    args = parse_args()
    company_data, contacts_data = load_input(args)

    result = run_identification_pipeline(
        company_data=company_data,
        contacts_data=contacts_data,
        top_n=args.top,
    )

    output = json.dumps(result.to_dict(), indent=2)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(output)
        print(f"Results written to {args.output}")
    else:
        print(output)


if __name__ == "__main__":
    main()
