---
title: YouTube Automation Design Specification
date: 2026-04-08
---

## Context
The user wants an automation that discovers YouTube channels based on keyword search, scrapes video descriptions to identify AI tools being used, and records the findings in a Google Sheet. The repository currently has no related code, so new scripts and documentation will be added.

## Selected Approach
**YouTube Data API + gspread** – Use the official YouTube Data API to search for channels matching keywords, fetch recent videos, parse descriptions for AI tool mentions, and write aggregated results to a Google Sheet via the `gspread` library.

## Design Overview
1. **Input**: List of keywords (provided via `config/keywords.txt`).
2. **Channel Discovery**: Use `youtube.googleapis.com/v3/search` with `type=channel` for each keyword to obtain channel IDs.
3. **Video Retrieval**: For each channel ID, fetch the latest videos using `youtube.googleapis.com/v3/search` with `type=video`.
4. **AI Tool Extraction**:
   - Define a list/regex of known AI tools (e.g., "ChatGPT", "Midjourney", "Stable Diffusion", "Claude").
   - Scan each video's `description` field for matches.
5. **Result Aggregation**: Build rows containing `Keyword`, `Channel ID`, `Channel Title`, `Video ID`, `Video Title`, `Detected AI Tools`.
6. **Google Sheet Writing**:
   - Use `gspread` with a service‑account JSON key stored in `.env` (`GOOGLE_SHEETS_CREDENTIALS`).
   - Create/open a sheet titled "YouTube AI Tools Discovery" and append rows.

## Components & Files
- `tools/yt_search_channels.py` – YouTube API authentication and channel search.
- `tools/yt_fetch_videos.py` – Retrieves recent videos for a channel.
- `tools/yt_extract_ai_tools.py` – Regex/list and parsing logic.
- `tools/yt_write_to_sheet.py` – Wrapper around `gspread` to write data.
- `tools/run_youtube_automation.py` – Orchestrator script tying all components together; reads keywords from `config/keywords.txt`.
- `config/keywords.txt` – Plain‑text list of search keywords (one per line).
- `workflows/youtube_automation.md` – Documentation of the workflow, required environment variables, and execution instructions.

## Dependencies
- `google-api-python-client` (YouTube Data API)
- `google-auth` / `oauth2client` for credentials
- `gspread` and `google-auth` for Google Sheets access
- `python-dotenv` for loading `.env`
- `requests` (optional for fallback HTTP calls)

## Verification & Testing
1. **Unit Tests** for each module using `pytest` with mocked YouTube API responses.
2. **Integration Test**: Run the orchestrator with a small set of test keywords against a test Google Sheet (separate sheet ID). Verify rows are created correctly.
3. **Manual Spot‑Check**: Review a few rows in the Google Sheet to confirm AI‑tool extraction accuracy.
4. **Error Handling**: Gracefully handle API quota errors, missing descriptions, and network failures, logging issues to stdout.

## Execution Steps (to be implemented later)
1. Install dependencies: `pip install -r requirements.txt` (update `requirements.txt`).
2. Set environment variables in `.env`:
   - `YT_API_KEY` – YouTube Data API key
   - `GOOGLE_SHEETS_CREDENTIALS` – Path to the service‑account JSON file
   - `GOOGLE_SHEET_ID` – Target Google Sheet ID
3. Populate `config/keywords.txt` with desired search terms.
4. Run `python tools/run_youtube_automation.py`.

---

*Please review this design specification. Once approved, I will proceed to implement the components and add the necessary workflow documentation.*