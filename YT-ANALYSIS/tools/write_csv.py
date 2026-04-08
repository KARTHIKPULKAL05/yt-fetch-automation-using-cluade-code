# tools/write_csv.py
"""Write a list of channel info dictionaries to a CSV file.

Expected input: list of dicts with keys ``keyword``, ``channel_id``, ``title``, ``subscribers``, ``viewCount``.
"""
import csv
from typing import List, Dict

def write_channels_csv(channels: List[Dict[str, str]], output_path: str = "youtube_ai_channels.csv") -> None:
    fieldnames = ["keyword", "channel_id", "title", "subscribers", "viewCount"]
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for ch in channels:
            writer.writerow({
                "keyword": ch.get("keyword", ""),
                "channel_id": ch.get("channel_id", ""),
                "title": ch.get("title", ""),
                "subscribers": ch.get("subscribers", ""),
                "viewCount": ch.get("viewCount", ""),
            })
    print(f"✅ CSV written to {output_path}")
