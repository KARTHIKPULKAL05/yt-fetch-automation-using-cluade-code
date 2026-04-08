# tools/run_full_discovery.py
"""Full discovery pipeline:
1. Load queries from ``config/queries.txt``.
2. Search YouTube for channels matching each query.
3. Enrich channel IDs with title, subscriber count, view count.
4. Write results to a CSV file.
"""
import sys, os
# Ensure project root is on path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from typing import List, Dict
from pathlib import Path
from dotenv import load_dotenv

# Load env for API keys
load_dotenv()

from tools.yt_search_channels import search_channels
from tools.youtube_enrich import enrich_channels
from tools.write_csv import write_channels_csv

def _load_queries(path: Path) -> List[str]:
    return [line.strip() for line in path.read_text().splitlines() if line.strip()]

def main():
    queries_path = Path(__file__).parents[1] / "config" / "queries.txt"
    queries = _load_queries(queries_path)
    print(f"Loaded {len(queries)} queries")
    # Search channels
    raw_channels = search_channels(queries)
    print(f"Found {len(raw_channels)} channels")
    # Enrich details
    ids = [c["channel_id"] for c in raw_channels]
    enriched = enrich_channels(ids)
    # Merge keyword info
    # Map channel_id -> keyword
    kw_map = {c["channel_id"]: c["keyword"] for c in raw_channels}
    merged = []
    for info in enriched:
        merged.append({
            "keyword": kw_map.get(info["channel_id"], ""),
            **info,
        })
    # Write CSV
    write_channels_csv(merged)

if __name__ == "__main__":
    main()
