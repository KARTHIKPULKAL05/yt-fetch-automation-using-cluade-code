#!/usr/bin/env python3
"""
Simple Firecrawl scraper for https://ai-2027.com/.
It fetches the homepage (or a list of pages) and extracts all headings (h1‑h3)
and any links that appear under those headings. The results are saved to a
JSON file (ai2027_data.json) in the current working directory.

Prerequisites (already in the repo):
- firecrawl-py
- beautifulsoup4
- python-dotenv (optional, for loading FIRECRAWL_API_KEY from a .env file)
"""

import os, sys, json
from pathlib import Path

# Load .env if present
try:
    from dotenv import load_dotenv
    load_dotenv(Path.cwd() / ".env")
except Exception:
    pass

api_key = os.getenv("FIRECRAWL_API_KEY")
if not api_key:
    sys.stderr.write("Error: FIRECRAWL_API_KEY not set.\n")
    sys.exit(1)

from firecrawl import FirecrawlApp
from bs4 import BeautifulSoup

BASE_URL = "https://ai-2027.com/"
client = FirecrawlApp(api_key=api_key)

# Crawl the homepage, ask for raw HTML
result = client.crawl(BASE_URL, params={"format": "html"})
html = result.get("data", "")
if not html:
    sys.stderr.write(f"Error: no HTML returned for {BASE_URL}\n")
    sys.exit(1)

soup = BeautifulSoup(html, "html.parser")

data = []
# Find headings h1‑h3 and capture their text and any links below them
for heading in soup.find_all(["h1", "h2", "h3"]):
    section = {
        "heading": heading.get_text(strip=True),
        "level": heading.name,
        "links": [],
    }
    # Look at sibling elements until the next heading of same or higher level
    for sibling in heading.find_next_siblings():
        if sibling.name in ["h1", "h2", "h3"]:
            # stop when we hit a heading of equal or higher level
            break
        for a in sibling.find_all("a", href=True):
            section["links"].append({"text": a.get_text(strip=True), "url": a["href"]})
    data.append(section)

output_path = Path.cwd() / "ai2027_data.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"✅ Scraping complete. {len(data)} sections saved to {output_path}")

if __name__ == "__main__":
    # Running as a script executes the above logic.
    pass
