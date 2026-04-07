#!/usr/bin/env python3
"""
Fire Crawl MCP server starter.

Usage (from Claude Code CLI or a terminal):
    python tools/fire_crawl.py   # launches the server
"""

import os
import sys
from pathlib import Path

# Load .env automatically (dotenv is a tiny dependency; it is safe to add)
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parents[1] / ".env")
except Exception:
    # If dotenv is missing, just continue – the env vars may already be set
    pass

api_key = os.getenv("FIRECRAWL_API_KEY")
if not api_key:
    sys.stderr.write("Error: FIRECRAWL_API_KEY is not set. Add it to .env or export it in your shell.\n")
    sys.exit(1)

from firecrawl import FirecrawlApp

def main() -> None:
    app = FirecrawlApp(api_key=api_key)
    print("✅ Fire Crawl client initialized. You can now use `app.crawl(url, params)` in your code.")

if __name__ == "__main__":
    main()
