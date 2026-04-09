"""
_yt_helpers.py

Utility functions that wrap the YouTube Data API. They are extracted from the existing scripts
(`fetch_youtube.py`, `fetch_ai_n8n_channels.py`, `fetch_nate_herkman_videos.py`) so the new
unified tool can reuse them without duplication.
"""

import os
import json
from pathlib import Path
from typing import List, Dict, Any

from googleapiclient.discovery import build

# ---------------------------------------------------------------------------
# Core service builder
# ---------------------------------------------------------------------------

def build_service() -> Any:
    """Create a YouTube Data API service using the key from the `.env` file.

    The environment variable `YOUTUBE_API_KEY` must be set. All scripts in the
    repo rely on this convention, so we keep it consistent.
    """
    api_key = os.getenv("YOUTUBE_API_KEY")
    if not api_key:
        raise RuntimeError("YOUTUBE_API_KEY not set in environment")
    return build("youtube", "v3", developerKey=api_key)

# ---------------------------------------------------------------------------
# Video helpers
# ---------------------------------------------------------------------------

def search_videos(service: Any, query: str, max_results: int = 50) -> List[Dict[str, Any]]:
    """Search YouTube for videos matching *query*.

    Returns a list of raw API items. Callers can enrich the items with statistics
    using :func:`add_video_stats`.
    """
    request = service.search().list(
        part="snippet",
        q=query,
        type="video",
        order="viewCount",
        maxResults=max_results,
    )
    resp = request.execute()
    return resp.get("items", [])


def add_video_stats(service: Any, videos: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Given a list of video dicts (as returned by :func:`search_videos`),
    fetch the `statistics` for each video and merge them into the dict.
    """
    video_ids = [v["id"]["videoId"] for v in videos if "id" in v and "videoId" in v["id"]]
    if not video_ids:
        return videos
    # YouTube API allows up to 50 IDs per request
    chunks = [video_ids[i : i + 50] for i in range(0, len(video_ids), 50)]
    stats_map = {}
    for chunk in chunks:
        resp = service.videos().list(part="statistics", id=",".join(chunk)).execute()
        for item in resp.get("items", []):
            stats_map[item["id"]] = item.get("statistics", {})
    # Merge stats back
    enriched = []
    for v in videos:
        vid_id = v["id"]["videoId"]
        v["statistics"] = stats_map.get(vid_id, {})
        enriched.append(v)
    return enriched

# ---------------------------------------------------------------------------
# Channel helpers
# ---------------------------------------------------------------------------

def search_channels(service: Any, query: str, max_results: int = 50) -> List[Dict[str, Any]]:
    """Search for channels that match *query*.

    Returns the raw channel search items.
    """
    request = service.search().list(
        part="snippet",
        q=query,
        type="channel",
        maxResults=max_results,
    )
    resp = request.execute()
    return resp.get("items", [])


def get_channel_details(service: Any, channel_id: str) -> Dict[str, Any]:
    """Retrieve full channel information (snippet + statistics) for *channel_id*.
    """
    resp = service.channels().list(part="snippet,statistics", id=channel_id).execute()
    items = resp.get("items", [])
    return items[0] if items else {}

def find_channel_by_name(service: Any, name: str) -> Dict[str, Any]:
    """Search for a channel with *name* and return the first matching channel details.
    """
    results = search_channels(service, name, max_results=5)
    if not results:
        raise RuntimeError(f"No channel found for name: {name}")
    channel_id = results[0]["id"]["channelId"]
    return get_channel_details(service, channel_id)

# ---------------------------------------------------------------------------
# Latest videos for a channel
# ---------------------------------------------------------------------------

def fetch_latest_videos(service: Any, channel_id: str, count: int = 10) -> List[Dict[str, Any]]:
    """Return the most recent *count* videos from *channel_id*.
    """
    request = service.search().list(
        part="snippet",
        channelId=channel_id,
        order="date",
        type="video",
        maxResults=count,
    )
    resp = request.execute()
    videos = []
    for item in resp.get("items", []):
        vid_id = item["id"]["videoId"]
        snippet = item["snippet"]
        videos.append({
            "video_id": vid_id,
            "title": snippet.get("title"),
            "description": snippet.get("description", ""),
            "published_at": snippet.get("publishedAt"),
            "channel_id": channel_id,
            "channel_title": snippet.get("channelTitle"),
        })
    return videos

# ---------------------------------------------------------------------------
# Helper to write JSON output to the .tmp directory
# ---------------------------------------------------------------------------

def write_json(data: Any, filename: str) -> Path:
    """Write *data* as pretty‑printed JSON to ``.tmp/<filename>`` and return the path.
    """
    out_path = Path('.tmp') / filename
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8'
    )
    return out_path

"""End of _yt_helpers.py"""
