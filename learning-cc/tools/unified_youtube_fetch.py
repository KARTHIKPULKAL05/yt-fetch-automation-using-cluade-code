"""
unified_youtube_fetch.py

A single entry‑point CLI that can perform three distinct YouTube Data API queries:

1. ``videos`` – fetch videos for one or more keywords.
2. ``channel`` – retrieve channel statistics for a given channel name or ID.
3. ``latest`` – fetch the most recent videos from a channel.

The implementation re‑uses the helpers defined in ``tools/_yt_helpers.py`` to avoid code
duplication. All results are saved as JSON under the ``.tmp`` directory and a short
summary is printed to stdout.
"""

import argparse
import json
import sys
from pathlib import Path

from tools._yt_helpers import (
    build_service,
    search_videos,
    add_video_stats,
    find_channel_by_name,
    get_channel_details,
    fetch_latest_videos,
    write_json,
)

# ---------------------------------------------------------------------------
# Sub‑command implementations
# ---------------------------------------------------------------------------

def cmd_videos(args: argparse.Namespace) -> None:
    """Fetch videos for the supplied comma‑separated *keywords*.

    The script mirrors the behaviour of ``fetch_youtube.py`` but limits the total
    number of returned videos to ``args.limit`` (default 200). Results are saved to
    ``.tmp/videos_result.json``.
    """
    service = build_service()
    keywords = [kw.strip() for kw in args.keywords.split(',') if kw.strip()]
    all_videos = []
    for kw in keywords:
        raw = search_videos(service, kw, max_results=args.per_keyword)
        enriched = add_video_stats(service, raw)
        # Transform into a flat dict similar to the original script
        for item in enriched:
            vid = item["id"]["videoId"]
            snippet = item["snippet"]
            stats = item.get("statistics", {})
            all_videos.append({
                "video_id": vid,
                "title": snippet.get("title"),
                "description": snippet.get("description", ""),
                "published_at": snippet.get("publishedAt"),
                "channel_id": snippet.get("channelId"),
                "channel_title": snippet.get("channelTitle"),
                "viewCount": int(stats.get("viewCount", 0)),
                "likeCount": int(stats.get("likeCount", 0)),
                "commentCount": int(stats.get("commentCount", 0)),
                "keywords": kw,
            })
            if len(all_videos) >= args.limit:
                break
        if len(all_videos) >= args.limit:
            break
    # Trim to the exact limit
    all_videos = all_videos[: args.limit]
    out_path = write_json(all_videos, "videos_result.json")
    print(f"Saved {len(all_videos)} videos to {out_path}")


def cmd_channel(args: argparse.Namespace) -> None:
    """Retrieve channel information.

    ``args.name`` may be a channel ID or a free‑form name. If it looks like an ID
    (starts with ``UC``) we skip the search step and request details directly.
    """
    service = build_service()
    if args.name.startswith("UC"):
        details = get_channel_details(service, args.name)
    else:
        details = find_channel_by_name(service, args.name)
    out_path = write_json(details, "channel_result.json")
    print(f"Channel info saved to {out_path}")


def cmd_latest(args: argparse.Namespace) -> None:
    """Fetch the most recent *count* videos from a channel.

    ``args.name`` can be a channel ID or a name – we resolve the ID first.
    """
    service = build_service()
    if args.name.startswith("UC"):
        channel_id = args.name
    else:
        details = find_channel_by_name(service, args.name)
        channel_id = details.get("id")
        if not channel_id:
            raise RuntimeError("Unable to resolve channel ID")
    videos = fetch_latest_videos(service, channel_id, count=args.count)
    out_path = write_json(videos, "latest_result.json")
    print(f"Saved {len(videos)} latest videos to {out_path}")

# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Unified YouTube Data API fetch tool",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # videos sub‑command
    p_v = subparsers.add_parser("videos", help="Fetch videos for keywords")
    p_v.add_argument(
        "--keywords",
        required=True,
        help="Comma‑separated list of search keywords",
    )
    p_v.add_argument(
        "--limit",
        type=int,
        default=200,
        help="Maximum total videos to return",
    )
    p_v.add_argument(
        "--per-keyword",
        type=int,
        default=50,
        help="Videos per keyword (max 50, API limit)",
    )
    p_v.set_defaults(func=cmd_videos)

    # channel sub‑command
    p_c = subparsers.add_parser("channel", help="Get channel statistics")
    p_c.add_argument("--name", required=True, help="Channel name or ID (UC…)")
    p_c.set_defaults(func=cmd_channel)

    # latest sub‑command
    p_l = subparsers.add_parser("latest", help="Fetch latest videos from a channel")
    p_l.add_argument("--name", required=True, help="Channel name or ID (UC…)")
    p_l.add_argument(
        "--count",
        type=int,
        default=10,
        help="Number of recent videos to retrieve",
    )
    p_l.set_defaults(func=cmd_latest)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    try:
        args.func(args)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
