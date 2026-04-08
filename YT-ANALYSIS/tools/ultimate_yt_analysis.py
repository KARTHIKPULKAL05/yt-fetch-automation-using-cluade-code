# tools/ultimate_yt_analysis.py
"""Ultimate YouTube analysis automation.

This script combines the existing YouTube automation utilities into a single configurable
tool. It can use either the YouTube Data API or the Firecrawl service for channel discovery,
fetch recent videos, extract AI‑tool mentions, and write the results to a CSV file, optionally
append to a Google Sheet, generate a PDF report, and delete legacy scripts.
"""

import argparse
import csv
import json
import os
import pathlib
import re
import subprocess
import sys
from typing import Any, Dict, List

# ---------------------------------------------------------------------------
# Ensure the project root is on sys.path for relative imports
# ---------------------------------------------------------------------------
project_root = pathlib.Path(__file__).resolve().parents[1]
if str(project_root) not in sys.path:
    sys.path.append(str(project_root))

from dotenv import load_dotenv

# Local helper modules
from tools.yt_fetch_videos import fetch_recent_videos
from tools.yt_extract_ai_tools import extract_ai_tools

# Import channel search helpers (YouTube API or Firecrawl)
from tools import yt_search_channels  # noqa: F401
from tools import firecrawl_search  # noqa: F401

load_dotenv()  # Load environment variables (YT_API_KEY, GOOGLE_SHEET_ID, etc.)

# ---------------------------------------------------------------------------
# YouTube API helper for channel description
# ---------------------------------------------------------------------------
from googleapiclient.discovery import build

def _build_youtube_service():
    api_key = os.getenv("YT_API_KEY")
    if not api_key:
        raise RuntimeError("YT_API_KEY not set in environment")
    return build("youtube", "v3", developerKey=api_key)

def get_channel_description(channel_id: str) -> str:
    """Return the channel description for a given channel ID."""
    service = _build_youtube_service()
    request = service.channels().list(part="snippet", id=channel_id)
    response = request.execute()
    items = response.get("items", [])
    if items:
        return items[0]["snippet"].get("description", "")
    return ""

# ---------------------------------------------------------------------------
# Argument parsing and helper functions
# ---------------------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Ultimate YouTube analysis script")
    parser.add_argument("--keywords", help="Comma‑separated list of niche keywords (e.g. 'ai,automation')")
    parser.add_argument("--channel-limit", type=int, default=20, help="Maximum number of channels per keyword")
    parser.add_argument(
        "--fields",
        nargs="*",
        default=["ai_tools", "channel_description"],
        help="Data fields to include (supported: ai_tools, channel_description)",
    )
    parser.add_argument("--use-firecrawl", action="store_true", help="Use Firecrawl for channel discovery (default: YouTube API)")
    parser.add_argument("--google-sheet", action="store_true", help="Append results to a Google Sheet (requires GOOGLE_SHEET_ID)")
    parser.add_argument("--csv-path", default="data/yt_analysis.csv", help="Path to output CSV file")
    parser.add_argument("--pdf", action="store_true", help="Generate PDF report after CSV creation")
    return parser.parse_args()

def prompt_if_missing(value: Any, prompt: str) -> str:
    if value:
        return value
    return input(prompt).strip()

def extract_channel_id(url: str) -> str:
    m = re.search(r"youtube\.com/channel/([A-Za-z0-9_-]+)", url)
    return m.group(1) if m else ""

def discover_channels_youtube(keywords: List[str], limit: int) -> List[Dict[str, str]]:
    all_channels = yt_search_channels.search_channels(keywords)
    return all_channels[: limit * len(keywords)]

def discover_channels_firecrawl(keywords: List[str], limit: int) -> List[Dict[str, str]]:
    urls = firecrawl_search.search_channels(keywords, max_results=limit)
    channels = []
    for url in urls:
        cid = extract_channel_id(url)
        if cid:
            channels.append({"channel_id": cid, "channel_url": url, "keyword": ",".join(keywords)})
    return channels

def build_rows(channels: List[Dict[str, str]]) -> List[Dict[str, Any]]:
    rows = []
    for ch in channels:
        channel_id = ch.get("channel_id") or extract_channel_id(ch.get("channel_url", ""))
        keyword = ch.get("keyword", "")
        # Channel description
        channel_desc = get_channel_description(channel_id)
        # Recent videos
        vids = fetch_recent_videos([channel_id], max_results=5)
        for vid in vids:
            row: Dict[str, Any] = {
                "Keyword": keyword,
                "Channel ID": channel_id,
                "Channel Description": channel_desc,
                "Video ID": vid.get("video_id", ""),
                "Video Title": vid.get("title", ""),
                "Video Description": vid.get("description", ""),
            }
            row["AI Tools"] = ", ".join(extract_ai_tools(row["Video Description"]))
            rows.append(row)
    return rows

def write_csv(rows: List[Dict[str, Any]], path: str) -> None:
    out_path = pathlib.Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        print("No data to write.")
        return
    fieldnames = list(rows[0].keys())
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"✅ CSV written to {out_path}")

def append_to_google_sheet(rows: List[Dict[str, Any]]) -> None:
    sheet_id = os.getenv("GOOGLE_SHEET_ID")
    if not sheet_id:
        raise RuntimeError("GOOGLE_SHEET_ID not set in environment")
    if not rows:
        return
    columns = list(rows[0].keys())
    values = [[row.get(col, "") for col in columns] for row in rows]
    payload = {"values": values}
    cmd = [
        "gws",
        "sheets",
        "spreadsheets",
        "values",
        "append",
        "--params",
        json.dumps(
            {
                "spreadsheetId": sheet_id,
                "range": "Sheet1!A1",
                "valueInputOption": "RAW",
                "insertDataOption": "INSERT_ROWS",
            }
        ),
        "--json",
        json.dumps(payload),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"Failed to append to Google Sheet: {result.stderr}")
    print("✅ Rows appended to Google Sheet.")

def generate_pdf(csv_path: str) -> None:
    from tools.write_pdf_report import write_rows_to_pdf
    rows = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append(r)
    if not rows:
        print("No data for PDF.")
        return
    write_rows_to_pdf(rows, output_path="youtube_ai_tools_report.pdf")

def delete_obsolete_scripts() -> None:
    obsolete = [
        "tools/firecrawl_search.py",
        "tools/run_youtube_automation.py",
        "tools/write_pdf_report.py",
        "tools/yt_extract_ai_tools.py",
        "tools/yt_fetch_videos.py",
        "tools/yt_search_channels.py",
    ]
    log_path = pathlib.Path("deleted_automations_log.txt")
    with log_path.open("a", encoding="utf-8") as log_f:
        for p in obsolete:
            p_path = pathlib.Path(p)
            if p_path.exists():
                log_f.write(f"Deleted {p}\n")
                p_path.unlink()
    print(f"Deleted obsolete scripts – see {log_path}")

def main() -> None:
    args = parse_args()
    keywords_input = prompt_if_missing(args.keywords, "Enter comma‑separated niche keywords: ")
    keywords = [k.strip() for k in keywords_input.split(",") if k.strip()]
    channel_limit = args.channel_limit
    # Channel discovery
    if args.use_firecrawl:
        channels = discover_channels_firecrawl(keywords, channel_limit)
    else:
        channels = discover_channels_youtube(keywords, channel_limit)
    rows = build_rows(channels)
    write_csv(rows, args.csv_path)
    if args.google_sheet:
        append_to_google_sheet(rows)
    if args.pdf:
        generate_pdf(args.csv_path)
    delete_obsolete_scripts()

if __name__ == "__main__":
    main()
