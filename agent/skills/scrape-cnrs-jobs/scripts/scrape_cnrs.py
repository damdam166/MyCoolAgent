#!/usr/bin/env python3
"""
Scrape all job listings from CNRS employment portal (emploi.cnrs.fr).
Saves results to data/jobs_raw.json
"""

import argparse
import json
import os
import re
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urljoin
from urllib.request import Request, urlopen

BASE = "https://emploi.cnrs.fr/Offres/Recherche.aspx"
UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0 Safari/537.36"
)

# All form fields required by the POST (based on the page's SearchForm inputs)
FORM_FIELDS = [
    "ctl00$CphMain$FormSearch$InputSearchBy=",
    "ctl00$CphMain$FormSearch$InputLocation=",
    "ctl00$CphMain$FormSearch$FiltersResearchField=",
    "ctl00$CphMain$FormSearch$FiltersCorps=",
    "ctl00$CphMain$FormSearch$FiltersActivity=",
    "ctl00$CphMain$FormSearch$FiltersJob=",
    "ctl00$CphMain$FormSearch$FiltersDegree=",
    "ctl00$CphMain$FormSearch$FiltersExperience=",
    "ctl00$CphMain$FormSearch$FiltersDuration=",
    "ctl00$CphMain$FormSearch$FiltersQuotity=",
    "ctl00$CphMain$FormSearch$ChxIsResearcher=on",  # show all researcher jobs
]


def fetch_page(page_num: int) -> str:
    """POST to Recherche.aspx with Page=<page_num> plus all FORM_FIELDS."""
    form_data: dict[str, str] = {}
    for field in FORM_FIELDS:
        key, _, value = field.partition("=")
        form_data[key] = value
    form_data["Page"] = str(page_num)

    body = urlencode(form_data).encode("utf-8")

    headers = {
        "User-Agent": UA,
        "Content-Type": "application/x-www-form-urlencoded",
    }

    try:
        resp = urlopen(
            Request(BASE, data=body, headers=headers, method="POST"),
            timeout=30,
        )

        try:
            return resp.read().decode("utf-8", errors="replace")
        finally:
            resp.close()

    except HTTPError as exc:
        print(f"HTTP error fetching page {page_num}: {exc.code} {exc.reason}")
        return ""
    except URLError as exc:
        print(f"Network error fetching page {page_num}: {exc.reason}")
        return ""


def parse_page(html: str) -> list:
    """Extract job cards from HTML."""
    jobs = []
    marker = '<li class="col-sm-3 mb-4">'
    cards = html.split(marker)[1:]  # skip empty part before first card

    for card in cards:
        m = re.search(r'<h3 class="h5"><a href="([^"]+)">([^<]+)</a>', card)
        if not m:
            continue

        link = m.group(1).strip()
        title = m.group(2).strip()
        link = urljoin(BASE, link)

        # Contract / duration / education / experience labels
        details = [
            d.strip()
            for d in re.findall(r'<li class="label">\s*<span>([^<]+)</span>', card)
        ]

        # Institute (first <strong> inside meta block)
        institute = None
        inst_m = re.search(
            r'<div class="meta meta-borderless">\s*<p>\s*<strong>([^<]+)</strong>',
            card,
        )
        if inst_m:
            institute = inst_m.group(1).strip()

        # Location (the <p> right after the institute paragraph)
        location = None
        loc_m = re.search(r"<strong>[^<]+</strong>\s*</p>\s*<p>([^<]+)</p>", card)
        if loc_m:
            location = loc_m.group(1).strip()

        # Publication date
        pub_date = None
        date_m = re.search(r'<p class="maj">([^<]+)</p>', card)
        if date_m:
            pub_date = date_m.group(1).strip()

        # "Nouveau" badge
        is_new = (
            "Nouveau" in card.split("meta meta-borderless", 1)[0]
            if "meta meta-borderless" in card
            else False
        )

        jobs.append(
            {
                "title": title,
                "link": link,
                "institute": institute,
                "location": location,
                "details": details,
                "pub_date": pub_date,
                "is_new": is_new,
            }
        )

    return jobs


def main():
    parser = argparse.ArgumentParser(description="Scrape CNRS job listings")
    parser.add_argument(
        "--page",
        type=int,
        default=None,
        help="Optional: scrape only this specific page number (0-indexed). If not provided, scrapes all pages.",
    )
    args = parser.parse_args()

    all_jobs = []
    page = 0

    print("Starting CNRS job scrape...")
    print(f"Base URL: {BASE}")

    if args.page is not None:
        # Scrape only the specified page
        print(f"Fetching specific page {args.page}...")
        html = fetch_page(args.page)
        jobs = parse_page(html)
        all_jobs.extend(jobs)
        print(f"  Found {len(jobs)} jobs on page {args.page}.")
    else:
        # Scrape all pages sequentially
        while True:
            print(f"Fetching page {page}...")
            html = fetch_page(page)
            jobs = parse_page(html)

            if not jobs:
                print(f"No jobs on page {page}; stopping.")
                break

            all_jobs.extend(jobs)
            print(f"  Found {len(jobs)} jobs (running total: {len(all_jobs)})")

            if len(jobs) < 20:
                print("Reached last page (fewer than 20 jobs).")
                break

            page += 1
            time.sleep(0.3)  # be polite to the server

    # Remove duplicates by link
    seen = set()
    unique = []
    for j in all_jobs:
        if j["link"] not in seen:
            seen.add(j["link"])
            unique.append(j)

    # Ensure data directory exists
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(os.path.dirname(script_dir), "data")
    try:
        os.makedirs(data_dir, exist_ok=True)
    except OSError as exc:
        print(f"Error: could not create data directory {data_dir}: {exc}")
        return

    # Save to JSON
    out_path = os.path.join(data_dir, "jobs_raw.json")
    try:
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(unique, f, ensure_ascii=False, indent=2)
    except OSError as exc:
        print(f"Error: could not write {out_path}: {exc}")
        return

    print(f"\n{'=' * 50}")
    print(f"Total jobs scraped: {len(all_jobs)}")
    print(f"Unique jobs: {len(unique)}")
    print(f"Saved to: {out_path}")
    print(f"{'=' * 50}")


if __name__ == "__main__":
    main()
