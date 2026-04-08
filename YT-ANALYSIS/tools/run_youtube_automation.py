# tools/run_youtube_automation.py
"""Orchestrator for the YouTube AI‑tool discovery automation.

It performs:
1. Load keywords from ``config/keywords.txt``.
2. Search YouTube for channels matching each keyword.
3. Fetch recent videos for each discovered channel.
4. Extract AI‑tool mentions from video descriptions.
5. aggregate the data and generate a PDF report using ``tools/write_pdf_report.py``.

Configuration is read from a ``.env`` file (``python-dotenv``). The required environment variables are:
- ``YT_API_KEY`` – YouTube Data API key.

The script is deliberately simple – error handling is minimal for brevity; production code should add retries, quota handling, etc.
"""

import os
from pathlib import Path
from typing import List, Dict
from dotenv import load_dotenv

# Local imports – the helper modules we created earlier
from tools.yt_search_channels import search_channels
from tools.yt_fetch_videos import fetch_recent_videos
from tools.yt_extract_ai_tools import extract_ai_tools
from tools.write_pdf_report import write_rows_to_pdf

load_dotenv()  # reads .env in the repo root

def _load_keywords(path: Path) -> List[str]:
    """Read a plain‑text file with one keyword per line, ignoring blanks."""
    if not path.is_file():
        raise FileNotFoundError(f"Keyword file not found: {path}")
    return [line.strip() for line in path.read_text().splitlines() if line.strip()]

def main(keywords: List[str] | None = None) -> None:
    # ---------------------------------------------------------------------
    # 1️⃣ Load keywords (either passed in or from config file)
    # ---------------------------------------------------------------------
    if keywords is None:
        keywords_path = Path(__file__).parents[2] / "config" / "keywords.txt"
        keywords = _load_keywords(keywords_path)

    # ---------------------------------------------------------------------
    # 2️⃣ Channel discovery
    # ---------------------------------------------------------------------
    channels = search_channels(keywords)
    channel_ids = [c["channel_id"] for c in channels]

    # ---------------------------------------------------------------------
    # 3️⃣ Fetch recent videos for each channel
    # ---------------------------------------------------------------------
    videos = fetch_recent_videos(channel_ids)

    # ---------------------------------------------------------------------
    # 4️⃣ Extract AI‑tool mentions and build rows for the report
    # ---------------------------------------------------------------------
    rows: List[Dict[str, str]] = []
    for vid in videos:
        tools_found = extract_ai_tools(vid.get("description", ""))
        # Find the matching channel info to retrieve the original keyword and title
        channel_info = next((c for c in channels if c["channel_id"] == vid["channel_id"]), {})
        rows.append({
            "Keyword": channel_info.get("keyword", ""),
            "Channel ID": vid["channel_id"],
            "Channel Title": channel_info.get("channel_title", ""),
            "Video ID": vid["video_id"],
            "Video Title": vid.get("title", ""),
            "Detected AI Tools": ",".join(tools_found),
        })

    # ---------------------------------------------------------------------
    # 5️⃣ Generate PDF report
    # ---------------------------------------------------------------------
    if rows:
        write_rows_to_pdf(rows)
        print("✅ PDF report generated: youtube_ai_tools_report.pdf")
    else:
        print("⚠️ No rows to report – nothing was written.")

if __name__ == "__main__":
    # Optional CLI – pass keywords as arguments, e.g.:
    #   python tools/run_youtube_automation.py ai "machine learning"
    import sys
    main(sys.argv[1:] if len(sys.argv) > 1 else None)
