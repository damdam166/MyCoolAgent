#!/usr/bin/env python3
"""
Search saved CNRS job listings for keywords.

Loads data/jobs_raw.json (produced by scrape_cnrs.py) and filters
jobs matching the given keyword(s).

Usage:
    python scripts/search_keywords.py --keywords "doctorat chimie"
    python scripts/search_keywords.py --keywords "postdoc" --institute "TOULOUSE"
    python scripts/search_keywords.py            # everything

Arguments:
    --keywords   Space-separated search terms
    --institute  Filter by institute name (case-insensitive)
    --location   Filter by location/city (case-insensitive)
    --field      Filter by a details field: contract, duration, education, experience
    --output     Output file path (default: search_results.json)
"""

import argparse
import json
import os
import sys


def load_jobs(path: str) -> list:
    """Load job listings from a JSON file."""
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: file not found: {path}")
        sys.exit(1)
    except json.JSONDecodeError as exc:
        print(f"Error: invalid JSON in {path}: {exc}")
        sys.exit(1)


def matches_keywords(job: dict, keywords: list[str]) -> bool:
    """Check if a job matches any of the given keywords."""
    # Search in title
    title = job.get("title", "").lower()
    # Search in details
    details = " ".join(job.get("details", [])).lower()
    # Search in institute
    institute = job.get("institute", "").lower()
    # Search in location
    location = job.get("location", "").lower()

    for kw in keywords:
        kw = kw.lower()
        if not (kw in title or kw in details or kw in institute or kw in location):
            return False
    return True


def filter_jobs(
    jobs: list,
    keywords: list[str],
    institute: str | None = None,
    location: str | None = None,
    field: str | None = None,
) -> list:
    """Filter jobs by keywords and optional extra criteria."""
    result = []
    for job in jobs:
        if not matches_keywords(job, keywords):
            continue

        # Optional institute filter
        if institute and institute.lower() not in job.get("institute", "").lower():
            continue

        # Optional location filter
        if location and location.lower() not in job.get("location", "").lower():
            continue

        # Optional field filter (matches against details list)
        if field:
            details = job.get("details", [])
            field_lower = field.lower()
            if not any(field_lower in d.lower() for d in details):
                continue

        result.append(job)
    return result


def main(argv: list | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Search CNRS job listings for keywords"
    )
    parser.add_argument(
        "--keywords",
        help="Space-separated search terms (e.g. 'doctorat chimie')",
    )
    parser.add_argument(
        "--institute",
        help="Filter by institute name",
    )
    parser.add_argument(
        "--location",
        help="Filter by location/city",
    )
    parser.add_argument(
        "--field",
        help="Filter by a details field: contract, duration, education, experience",
    )
    parser.add_argument(
        "--output",
        default="search_results.json",
        help="Output file path (default: search_results.json)",
    )

    args = parser.parse_args(argv)

    # Determine path to the jobs data file
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(os.path.dirname(script_dir), "data", "jobs_raw.json")

    jobs = load_jobs(data_path)
    print(f"Loaded {len(jobs)} jobs from {data_path}")

    if args.keywords != None:
        keywords = args.keywords.split()
    else:
        keywords = []

    filtered = filter_jobs(
        jobs,
        keywords,
        institute=args.institute,
        location=args.location,
        field=args.field,
    )

    print(f"\nFound {len(filtered)} matching jobs for keywords: '{args.keywords}'")
    if args.institute:
        print(f"  Institute filter: {args.institute}")
    if args.location:
        print(f"  Location filter: {args.location}")
    if args.field:
        print(f"  Field filter: {args.field}")

    if not filtered:
        print("No jobs matched your criteria.")
        return

    # Print summary to console
    for i, job in enumerate(filtered, 1):
        print(f"\n{i}. {job['title']}")
        print(f"   Institute: {job['institute']}")
        print(f"   Location: {job['location']}")
        print(f"   Details: {', '.join(job['details'])}")
        print(f"   Published: {job['pub_date']}")
        print(f"   Link: {job['link']}")

    # Optionally save to JSON
    out_path = args.output
    try:
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(filtered, f, ensure_ascii=False, indent=2)
        print(f"\nResults also saved to: {out_path}")
    except OSError as exc:
        print(f"Warning: could not write {out_path}: {exc}")


if __name__ == "__main__":
    main()
