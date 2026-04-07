#!/usr/bin/env python3
"""
Scrape all remote job listings from dailyremote.com (21 pages) using the Fire Crawl MCP server
and export them to an Excel file (dailyremote_jobs.xlsx).

Requirements:
- firecrawl-py (already installed)
- pandas
- beautifulsoup4
- python-dotenv (for loading .env)
"""

import os
import sys
from pathlib import Path

# Load environment variables (FIRECRAWL_API_KEY) from .env
try:
    # from dotenv import load_dotenv
+    # Load .env from the project root (current working directory)
+    load_dotenv(Path.cwd() / ".env")
except Exception:
    pass

api_key = os.getenv("FIRECRAWL_API_KEY")
if not api_key:
    sys.stderr.write("Error: FIRECRAWL_API_KEY not set in .env\n")
    sys.exit(1)

# Firecrawl client
from firecrawl import FirecrawlApp

# Base URL – the site uses pagination like /page/1, /page/2, ...
BASE_URL = "https://dailyremote.com/page/"
TOTAL_PAGES = 21

# Collect job entries
jobs = []

client = FirecrawlApp(api_key=api_key)

for page in range(1, TOTAL_PAGES + 1):
    url = f"{BASE_URL}{page}"
    # Fetch raw HTML via Firecrawl (format html)
    result = client.crawl(url, params={"format": "html"})
    html = result.get("data", "")
    if not html:
        sys.stderr.write(f"Warning: No HTML returned for {url}\n")
        continue
    # Parse with BeautifulSoup
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "html.parser")
    # The site structure: each job is inside a <div class="job-card"> (example)
    # Adjust selectors based on actual markup; we attempt a generic extraction.
    for card in soup.select("div.job-card"):
        title_el = card.select_one("h2")
        company_el = card.select_one(".company")
        location_el = card.select_one(".location")
        link_el = card.select_one("a")
        title = title_el.get_text(strip=True) if title_el else ""
        company = company_el.get_text(strip=True) if company_el else ""
        location = location_el.get_text(strip=True) if location_el else ""
        link = link_el["href"] if link_el and link_el.has_attr("href") else url
        jobs.append({
            "title": title,
            "company": company,
            "location": location,
            "url": link,
        })
    # Optional progress output
    print(f"Processed page {page}/{TOTAL_PAGES}, collected {len(jobs)} jobs so far")

# Export to Excel
if not jobs:
    sys.stderr.write("No jobs collected. Exiting.\n")
    sys.exit(1)

import pandas as pd

df = pd.DataFrame(jobs)
output_path = Path.cwd() / "dailyremote_jobs.xlsx"
df.to_excel(output_path, index=False)
print(f"✅ Finished. {len(jobs)} jobs saved to {output_path}")

if __name__ == "__main__":
    # Running as script triggers the above logic automatically
    pass
