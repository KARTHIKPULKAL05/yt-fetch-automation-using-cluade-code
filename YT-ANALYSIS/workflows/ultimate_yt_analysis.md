# Ultimate YouTube Analysis Workflow

This workflow documents the **ultimate YouTube analysis script** (`tools/ultimate_yt_analysis.py`).

## Purpose
Combine all existing YouTube‑automation utilities into a single configurable tool that can:
- Discover channels based on niche keywords (YouTube Data API **or** Firecrawl).
- Fetch recent videos for each channel.
- Extract AI‑tool mentions from video descriptions.
- Export results to a CSV file, optionally a Google Sheet, and optionally a PDF report.
- Clean up legacy automation scripts.

## Prerequisites
1. **Environment variables** (place in `.env` at the repository root):
   - `YT_API_KEY` – YouTube Data API key.
   - `FIRECRAWL_API_KEY` – Firecrawl API key (if using `--use-firecrawl`).
   - `GOOGLE_SHEET_ID` – Google Sheet ID (required only if `--google-sheet` is used).
2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Ensure the `gws` CLI is installed and authenticated for Google Sheets operations (required for `--google-sheet`).

## Usage
```bash
python tools/ultimate_yt_analysis.py \
    --keywords "ai,automation" \
    --channel-limit 30 \
    --fields subscribers video_title ai_tools \
    --google-sheet \
    --csv-path data/yt_analysis.csv \
    --pdf
```
- Omit any flag to be prompted interactively.
- Use `--use-firecrawl` to employ Firecrawl instead of the YouTube Data API for channel discovery.

## What the script does
1. **Prompt / parse arguments** for keywords, limits, fields, and output options.
2. **Channel discovery** – either via `yt_search_channels.search_channels` or `firecrawl_search.search_channels`.
3. **Video fetching** – uses `yt_fetch_videos.fetch_recent_videos`.
4. **AI‑tool extraction** – `yt_extract_ai_tools.extract_ai_tools`.
5. **CSV export** – mandatory.
6. **Google Sheet export** – optional (`gws` CLI).
7. **PDF report** – optional (`write_pdf_report.py`).
8. **Cleanup** – deletes legacy automation scripts and writes `deleted_automations_log.txt`.

## Verification
- Run the script with a small keyword set and verify the CSV is created.
- If `--google-sheet` is used, confirm rows appear in the target sheet.
- If `--pdf` is used, ensure `youtube_ai_tools_report.pdf` is generated.
- Check `deleted_automations_log.txt` lists the removed old scripts.
