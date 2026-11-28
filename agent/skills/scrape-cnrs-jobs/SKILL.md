---
name: "scrape-cnrs-jobs"
description: "Scrape CNRS employment portal (emploi.cnrs.fr) for job listings, then search within saved results for keywords such as 'doctorat', 'postdoc', 'ingénieur', etc. Supports filtering by contract type, location, and other job attributes."
version: 2
created: "2026-01-02"
updated: "2026-01-02"
---

## When to Use

When you need to scrape all current job listings from the CNRS employment portal (emploi.cnrs.fr/Offres/Recherche.aspx) and either:

- Save the complete job dataset to JSON for later analysis
- Search saved results for specific keywords (e.g., "doctorat", "postdoc", "chimie", "ingénieur", "stage")
- Retrieve job details such as title, institute, location, contract type, duration, education level, and publication date

## Procedure

### 1. Scrape all job listings from CNRS portal

Run the scraper to collect all available jobs across all pages:

```bash
python scripts/scrape_cnrs.py
```

This will:

- POST to the CNRS search form with pagination parameters
- Extract all job cards from every page (total ~255 jobs across 13+ pages)
- Save the complete dataset to `data/jobs_raw.json`

**Optional: Scrape a specific page only.** Use `--page` with a 0-indexed page number:

```bash
python scripts/scrape_cnrs.py --page 2
```

This scrapes only page 2 (the third page) and saves its results to `data/jobs_raw.json`. Without `--page`, the script scrapes all pages sequentially.

**To fetch only the most recent job postings**, scrape page 0 (the first page):

```bash
python scripts/scrape_cnrs.py --page 0
```

Page 0 contains the 20 most recently published jobs.

### 2. Search saved results for keywords

After scraping, search the JSON file for specific terms:

```bash
python scripts/search_keywords.py --keywords "doctorat chimie"
```

A more precise documentation:

```bash
scrape-cnrs-jobs  >>  python scripts/search_keywords.py --help
usage: search_keywords.py [-h] [--keywords KEYWORDS] [--institute INSTITUTE] [--location LOCATION] [--field FIELD] [--output OUTPUT]

Search CNRS job listings for keywords

options:
  -h, --help            show this help message and exit
  --keywords KEYWORDS   Space-separated search terms (e.g. 'doctorat chimie')
  --institute INSTITUTE
                        Filter by institute name
  --location LOCATION   Filter by location/city
  --field FIELD         Filter by a details field: contract, duration, education, experience
  --output OUTPUT       Output file path (default: search_results.json)
```

The script will:

- Load the previously saved `data/jobs_raw.json`
- Prompt for keywords (or accept via `--keywords` argument)
- Display all jobs matching the criteria
- Show matching job titles, institutes, locations, and details

## Scripts

### `scripts/scrape_cnrs.py`

Fetches all pages from the CNRS employment portal and saves raw job data.

**Output:** `data/jobs_raw.json` containing all scraped jobs with fields:

- `title`: Job title
- `link`: Full URL to the job posting
- `institute`: Research institute or laboratory
- `location`: City and department
- `details`: List of contract type, duration, education, experience
- `pub_date`: Publication date
- `is_new`: Whether the job is marked "Nouveau" (new)

### `scripts/search_keywords.py`

Searches the saved JSON for user-specified keywords.

**Usage:**

```bash
python scripts/search_keywords.py --keywords "doctorat"
python scripts/search_keywords.py --keywords "postdoc chimie" --institute "TOULOUSE"
python scripts/search_keywords.py
```

**Options:**

- `--keywords` (required): Space-separated search terms
- `--institute`: Filter by institute name
- `--location`: Filter by location/department
- `--field`: Filter by job details field (contract type, duration, etc.)

### `scripts/list_jobs.py`

Lists a summary of all scraped jobs for quick browsing.

## Pitfalls

- The CNRS portal uses dynamic pagination via POST requests; the scraper handles this automatically
- Some job details may be incomplete depending on how the page renders in headless curl
- Keyword search is case-insensitive and matches against title and details fields
- The portal may limit access to certain job categories without authentication
- Network errors or changes to the portal structure may require script updates

## Example Output

After running `python scripts/scrape_cnrs.py`, you'll get a `data/jobs_raw.json` file with ~255 jobs. Running `python scripts/search_keywords.py --keywords "doctorat"` will filter and display only Doctorat-level positions.

## Requirements

- Python 3.8+
- No external Python dependencies required for the base scripts
