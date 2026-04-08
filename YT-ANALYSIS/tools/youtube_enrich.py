# tools/youtube_enrich.py
"""Helper to fetch YouTube channel details in batch.

The ``enrich_channels`` function accepts a list of YouTube channel IDs and returns a list of
metadata dictionaries containing ``channel_id``, ``title``, ``subscribers`` and ``viewCount``.
"""
import os
from typing import List, Dict
from googleapiclient.discovery import build

def _build_service():
    api_key = os.getenv("YT_API_KEY")
    if not api_key:
        raise RuntimeError("YT_API_KEY not set in environment")
    return build("youtube", "v3", developerKey=api_key)

def enrich_channels(channel_ids: List[str]) -> List[Dict[str, str]]:
    service = _build_service()
    results: List[Dict[str, str]] = []
    # YouTube API allows up to 50 ids per request
    for i in range(0, len(channel_ids), 50):
        batch = channel_ids[i : i + 50]
        request = service.channels().list(
            part="snippet,statistics",
            id=",".join(batch),
        )
        response = request.execute()
        for item in response.get("items", []):
            stats = item["statistics"]
            results.append({
                "channel_id": item["id"],
                "title": item["snippet"]["title"],
                "subscribers": stats.get("subscriberCount", "0"),
                "viewCount": stats.get("viewCount", "0"),
            })
    return results
