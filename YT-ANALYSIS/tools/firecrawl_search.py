# tools/firecrawl_search.py
"""Utility to perform a web search using Firecrawl.

Requires the environment variable ``FIRECRAWL_API_KEY``.

The ``search_channels`` function takes a list of query strings, calls the
Firecrawl ``/v1/crawl`` endpoint for each query, and returns a list of URLs that
match ``youtube.com/channel/``.
"""
import os
import json
import requests
from typing import List

def _get_api_key() -> str:
    key = os.getenv("FIRECRAWL_API_KEY")
    if not key:
        raise RuntimeError("FIRECRAWL_API_KEY not set in environment")
    return key

def search_channels(queries: List[str], max_results: int = 10) -> List[str]:
    """Search Firecrawl for YouTube channel URLs.

    Args:
        queries: List of search query strings.
        max_results: Maximum number of URLs to return per query.
    Returns:
        List of YouTube channel URLs.
    """
    api_key = _get_api_key()
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    urls: List[str] = []
    for q in queries:
        payload = {"url": f"https://www.google.com/search?q={q}", "includeHtml": False}
        resp = requests.post("https://api.firecrawl.dev/v1/crawl", headers=headers, json=payload)
        if resp.status_code != 200:
            raise RuntimeError(f"Firecrawl request failed: {resp.status_code} {resp.text}")
        data = resp.json()
        # Firecrawl returns a list of ``links`` in the ``metadata`` field (simplified)
        for link in data.get("metadata", {}).get("links", []):
            href = link.get("href", "")
            if "youtube.com/channel/" in href:
                urls.append(href)
                if len(urls) >= max_results:
                    break
        if len(urls) >= max_results:
            break
    return urls
