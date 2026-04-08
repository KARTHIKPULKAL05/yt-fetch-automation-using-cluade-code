# YouTube Automation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task‑by‑task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Discover YouTube channels matching user‑provided keywords, scrape recent video descriptions to extract mentions of AI tools, and record the aggregated results in a Google Sheet.

**Architecture:** The automation is a small Python CLI that orchestrates three logical layers – YouTube Data API for discovery, description parsing for AI‑tool extraction, and Google Sheets write‑back via the Google Workspace CLI (`gcloud alpha sheets`).

**Tech Stack:** Python 3.11, `google-api-python-client`, `gspread` (fallback), `python-dotenv`, `requests`, Google Workspace CLI (`gcloud`), `pytest` for testing.

---

### Task 1: Project Scaffold & Dependency Management

**Files:**
- Create: `requirements.txt`
- Create: `pyproject.toml` (optional, for style)
- Create: `.env.example`
- Create: `config/keywords.txt`
- Modify: `.gitignore` (add credential files)

- [ ] **Step 1: Write `requirements.txt`**

```text
google-api-python-client>=2.126.0
gspread>=6.1.0
google-auth>=2.30.0
python-dotenv>=1.0.1
requests>=2.32.3
pytest>=8.2.2
```

- [ ] **Step 2: Write `.env.example`**

```text
# YouTube Data API key
YT_API_KEY=YOUR_YOUTUBE_API_KEY

# Path to Google service‑account JSON (used by gspread)
GOOGLE_SHEETS_CREDENTIALS=path/to/service_account.json

# Google Sheet ID where results will be stored
GOOGLE_SHEET_ID=YOUR_GOOGLE_SHEET_ID
```

- [ ] **Step 3: Write `config/keywords.txt` (sample keywords)**

```text
artificial intelligence
machine learning
prompt engineering
```

- [ ] **Step 4: Update `.gitignore`**

```text
# Local env file
.env
# Service account JSON (should never be committed)
service_account.json
```

- [ ] **Step 5: Commit scaffold**

```bash
git add requirements.txt .env.example config/keywords.txt .gitignore
git commit -m "chore: scaffold project and add dependencies"
```

---

### Task 2: YouTube API Helper (`tools/yt_search_channels.py`)

**Files:**
- Create: `tools/yt_search_channels.py`
- Modify: `tools/__init__.py` (optional for package import)

- [ ] **Step 1: Write failing test** (`tests/tools/test_yt_search_channels.py`)

```python
import os
from pathlib import Path
from tools.yt_search_channels import search_channels


def test_search_channels_returns_list(monkeypatch):
    # Mock environment variable and API client
    monkeypatch.setenv("YT_API_KEY", "test-key")
    # Patch the build service to return a dummy response
    class DummyService:
        def search(self):
            return self
        def list(self, **kwargs):
            return self
        def execute(self):
            return {
                "items": [
                    {"id": {"channelId": "UC123"}, "snippet": {"title": "AI Channel"}}
                ]
            }
    monkeypatch.setattr('googleapiclient.discovery.build', lambda *args, **kwargs: DummyService())
    result = search_channels(["ai"])
    assert isinstance(result, list)
    assert result[0]["channel_id"] == "UC123"
```

- [ ] **Step 2: Run test (should fail)**

```bash
pytest tests/tools/test_yt_search_channels.py::test_search_channels_returns_list -q
```

- [ ] **Step 3: Implement `search_channels`**

```python
# tools/yt_search_channels.py
import os
from typing import List, Dict
from googleapiclient.discovery import build
from dotenv import load_dotenv

load_dotenv()

def _build_youtube_service():
    api_key = os.getenv("YT_API_KEY")
    if not api_key:
        raise RuntimeError("YT_API_KEY not set in environment")
    return build("youtube", "v3", developerKey=api_key)

def search_channels(keywords: List[str]) -> List[Dict[str, str]]:
    """Search YouTube for channels matching any of the supplied keywords.

    Returns a list of dicts with ``channel_id`` and ``channel_title``.
    """
    service = _build_youtube_service()
    results = []
    for kw in keywords:
        request = service.search().list(
            q=kw,
            type="channel",
            part="snippet",
            maxResults=10,
        )
        response = request.execute()
        for item in response.get("items", []):
            results.append({
                "channel_id": item["id"]["channelId"],
                "channel_title": item["snippet"]["title"],
                "keyword": kw,
            })
    return results
```

- [ ] **Step 4: Re‑run test (should pass)**

```bash
pytest tests/tools/test_yt_search_channels.py::test_search_channels_returns_list -q
```

- [ ] **Step 5: Commit implementation**

```bash
git add tools/yt_search_channels.py tests/tools/test_yt_search_channels.py
git commit -m "feat(tools): implement channel search via YouTube Data API"
```

---

### Task 3: Video Retrieval Helper (`tools/yt_fetch_videos.py`)

**Files:**
- Create: `tools/yt_fetch_videos.py`
- Create: `tests/tools/test_yt_fetch_videos.py`

- [ ] **Step 1: Write failing test**

```python
import os
from tools.yt_fetch_videos import fetch_recent_videos

def test_fetch_recent_videos_returns_list(monkeypatch):
    monkeypatch.setenv("YT_API_KEY", "test-key")
    class DummyService:
        def search(self):
            return self
        def list(self, **kwargs):
            return self
        def execute(self):
            return {
                "items": [
                    {"id": {"videoId": "vid123"}, "snippet": {"title": "Demo AI", "description": "..."}}
                ]
            }
    monkeypatch.setattr('googleapiclient.discovery.build', lambda *args, **kwargs: DummyService())
    videos = fetch_recent_videos(["UC123"])
    assert isinstance(videos, list)
    assert videos[0]["video_id"] == "vid123"
```

- [ ] **Step 2: Run test (fail)**

- [ ] **Step 3: Implement function**

```python
# tools/yt_fetch_videos.py
import os
from typing import List, Dict
from googleapiclient.discovery import build
from dotenv import load_dotenv

load_dotenv()

def _build_youtube_service():
    api_key = os.getenv("YT_API_KEY")
    if not api_key:
        raise RuntimeError("YT_API_KEY not set")
    return build("youtube", "v3", developerKey=api_key)

def fetch_recent_videos(channel_ids: List[str], max_results: int = 5) -> List[Dict[str, str]]:
    """Fetch the most recent *max_results* videos for each channel.

    Returns a list of dicts containing ``video_id``, ``title``, ``description``, and ``channel_id``.
    """
    service = _build_youtube_service()
    videos: List[Dict[str, str]] = []
    for cid in channel_ids:
        request = service.search().list(
            channelId=cid,
            type="video",
            part="snippet",
            order="date",
            maxResults=max_results,
        )
        resp = request.execute()
        for item in resp.get("items", []):
            snippet = item["snippet"]
            videos.append({
                "video_id": item["id"]["videoId"],
                "title": snippet["title"],
                "description": snippet.get("description", ""),
                "channel_id": cid,
            })
    return videos
```

- [ ] **Step 4: Re‑run test (pass)**

- [ ] **Step 5: Commit**

```bash
git add tools/yt_fetch_videos.py tests/tools/test_yt_fetch_videos.py
git commit -m "feat(tools): fetch recent videos for channel IDs"
```

---

### Task 4: AI‑Tool Extraction (`tools/yt_extract_ai_tools.py`)

**Files:**
- Create: `tools/yt_extract_ai_tools.py`
- Create: `tests/tools/test_yt_extract_ai_tools.py`

- [ ] **Step 1: Write failing test**

```python
from tools.yt_extract_ai_tools import extract_ai_tools

def test_extract_ai_tools_detects_known_tools():
    description = "We used ChatGPT and Midjourney to generate assets. Also tried Stable Diffusion."
    tools = extract_ai_tools(description)
    assert set(tools) == {"ChatGPT", "Midjourney", "Stable Diffusion"}
```

- [ ] **Step 2: Run test (fail)**

- [ ] **Step 3: Implement extraction**

```python
# tools/yt_extract_ai_tools.py
import re
from typing import List, Set

# Known AI tool names – can be expanded later
KNOWN_TOOLS = [
    "ChatGPT",
    "Claude",
    "Bard",
    "Midjourney",
    "Stable Diffusion",
    "DALL·E",
    "Runway",
    "RunwayML",
]

# Build a case‑insensitive regex that matches whole words
_PATTERN = re.compile(r"\b(" + "|".join(map(re.escape, KNOWN_TOOLS)) + r")\b", re.IGNORECASE)

def extract_ai_tools(text: str) -> List[str]:
    """Return a list of unique AI‑tool names found in *text* preserving original capitalisation.
    """
    found: Set[str] = set()
    for match in _PATTERN.finditer(text):
        # Normalise to the canonical name from KNOWN_TOOLS (case‑insensitive lookup)
        token = match.group(0)
        for canon in KNOWN_TOOLS:
            if token.lower() == canon.lower():
                found.add(canon)
                break
    return sorted(found)
```

- [ ] **Step 4: Re‑run test (pass)**

- [ ] **Step 5: Commit**

```bash
git add tools/yt_extract_ai_tools.py tests/tools/test_yt_extract_ai_tools.py
git commit -m "feat(tools): extract AI tool mentions from video descriptions"
```

---

### Task 5: Google Sheets Writer (`tools/yt_write_to_sheet.py`)

**Files:**
- Create: `tools/yt_write_to_sheet.py`
- Create: `tests/tools/test_yt_write_to_sheet.py`

- [ ] **Step 1: Write failing test (mock gcloud CLI)**

```python
import subprocess
from unittest.mock import patch
from tools.yt_write_to_sheet import write_rows_to_sheet


def test_write_rows_calls_gcloud(monkeypatch):
    mock_run = monkeypatch.patch('subprocess.run')
    rows = [
        {"keyword": "ai", "channel_id": "UC1", "channel_title": "AI Channel",
         "video_id": "v1", "video_title": "Demo", "ai_tools": "ChatGPT,Midjourney"}
    ]
    write_rows_to_sheet(rows)
    # Ensure gcloud was invoked with expected arguments (simplified check)
    assert mock_run.called
    args = mock_run.call_args[0][0]
    assert "gcloud" in args[0]
    assert "alpha" in args
```

- [ ] **Step 2: Run test (fail)**

- [ ] **Step 3: Implement writer using Google Workspace CLI**

```python
# tools/yt_write_to_sheet.py
import os
import json
import subprocess
from typing import List, Dict
from dotenv import load_dotenv

load_dotenv()

def _ensure_sheet_exists():
    sheet_id = os.getenv("GOOGLE_SHEET_ID")
    if not sheet_id:
        raise RuntimeError("GOOGLE_SHEET_ID not set in .env")
    return sheet_id

def write_rows_to_sheet(rows: List[Dict[str, str]]) -> None:
    """Write *rows* to the Google Sheet identified by ``GOOGLE_SHEET_ID``.

    The Google Workspace CLI (`gcloud alpha sheets`) is used to append JSON‑encoded rows.
    """
    sheet_id = _ensure_sheet_exists()
    # Prepare payload – array of objects
    payload = json.dumps({"values": rows})
    cmd = [
        "gcloud",
        "alpha",
        "sheets",
        "rows",
        "append",
        "--sheet-id",
        sheet_id,
        "--json",
        payload,
    ]
    # Run the command, capture any error
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"Google Sheets write failed: {result.stderr}")
```

- [ ] **Step 4: Re‑run test (pass)**

- [ ] **Step 5: Commit**

```bash
git add tools/yt_write_to_sheet.py tests/tools/test_yt_write_to_sheet.py
git commit -m "feat(tools): write aggregated rows to Google Sheet via gcloud CLI"
```

---

### Task 6: Orchestrator CLI (`tools/run_youtube_automation.py`)

**Files:**
- Create: `tools/run_youtube_automation.py`
- Create: `tests/integration/test_full_flow.py`

- [ ] **Step 1: Write integration test (uses fakes/mocks)**

```python
import os
from unittest.mock import patch
from tools.run_youtube_automation import main

def test_full_flow(monkeypatch):
    # Prepare environment
    monkeypatch.setenv("YT_API_KEY", "test-key")
    monkeypatch.setenv("GOOGLE_SHEET_ID", "sheet-id")
    # Mock all helper functions
    monkeypatch.setattr('tools.yt_search_channels.search_channels', lambda ks: [{"channel_id": "UC1", "channel_title": "AI Channel", "keyword": ks[0]}])
    monkeypatch.setattr('tools.yt_fetch_videos.fetch_recent_videos', lambda ids: [{"video_id": "v1", "title": "Demo", "description": "ChatGPT used", "channel_id": ids[0]}])
    monkeypatch.setattr('tools.yt_extract_ai_tools.extract_ai_tools', lambda txt: ["ChatGPT"])
    monkeypatch.setattr('tools.yt_write_to_sheet.write_rows_to_sheet', lambda rows: None)
    # Run orchestrator – should finish without exception
    main(["ai"])
```

- [ ] **Step 2: Run test (fail)**

- [ ] **Step 3: Implement orchestrator**

```python
# tools/run_youtube_automation.py
import sys
from pathlib import Path
from typing import List

from tools.yt_search_channels import search_channels
from tools.yt_fetch_videos import fetch_recent_videos
from tools.yt_extract_ai_tools import extract_ai_tools
from tools.yt_write_to_sheet import write_rows_to_sheet

def _load_keywords(path: Path) -> List[str]:
    return [line.strip() for line in path.read_text().splitlines() if line.strip()]

def main(keywords: List[str] | None = None) -> None:
    """Entry‑point for the YouTube automation.

    * If *keywords* is ``None`` the function reads ``config/keywords.txt``.
    * Results are written to the Google Sheet defined by ``GOOGLE_SHEET_ID``.
    """
    if keywords is None:
        keywords = _load_keywords(Path(__file__).parents[2] / "config" / "keywords.txt")

    # 1️⃣ Discover channels
    channels = search_channels(keywords)
    channel_ids = [c["channel_id"] for c in channels]

    # 2️⃣ Fetch recent videos per channel
    videos = fetch_recent_videos(channel_ids)

    # 3️⃣ Extract AI‑tool mentions and build rows
    rows = []
    for vid in videos:
        tools_found = extract_ai_tools(vid.get("description", ""))
        # Find the keyword & channel title from the original channel list
        channel_info = next((c for c in channels if c["channel_id"] == vid["channel_id"]), {})
        rows.append({
            "keyword": channel_info.get("keyword", ""),
            "channel_id": vid["channel_id"],
            "channel_title": channel_info.get("channel_title", ""),
            "video_id": vid["video_id"],
            "video_title": vid.get("title", ""),
            "ai_tools": ",".join(tools_found),
        })

    # 4️⃣ Persist to Google Sheet
    if rows:
        write_rows_to_sheet(rows)

if __name__ == "__main__":
    # Optional CLI: pass keywords as args, e.g. python run_youtube_automation.py ai "machine learning"
    main(sys.argv[1:] if len(sys.argv) > 1 else None)
```

- [ ] **Step 4: Re‑run integration test (pass)**

- [ ] **Step 5: Commit orchestrator**

```bash
git add tools/run_youtube_automation.py tests/integration/test_full_flow.py
git commit -m "feat: orchestrator CLI to run full YouTube automation pipeline"
```

---

### Task 7: CI / Linting (optional but recommended)

**Files:**
- Create: `.github/workflows/ci.yml`

- [ ] **Step 1: Write CI workflow**

```yaml
name: CI
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt
          pip install pytest
      - name: Run tests
        run: pytest -q
```

- [ ] **Step 2: Commit CI file**

```bash
git add .github/workflows/ci.yml
git commit -m "ci: add GitHub Actions workflow for tests"
```

---

### Task 8: Documentation Update

**Files:**
- Update: `README.md` (or create if missing)

- [ ] **Step 1: Write usage section**

```markdown
## YouTube AI‑Tool Discovery Automation

### Prerequisites
- Python 3.11+
- Google Cloud SDK (`gcloud`) with the **Alpha** component installed (`gcloud components install alpha`)
- YouTube Data API key (store in `.env` as `YT_API_KEY`)
- Service‑account JSON with permission to edit the target Google Sheet (store path in `.env` as `GOOGLE_SHEETS_CREDENTIALS`)
- Google Sheet ID placed in `.env` as `GOOGLE_SHEET_ID`

### Installation
```bash
pip install -r requirements.txt
```

### Run the automation
```bash
python tools/run_youtube_automation.py "artificial intelligence" "machine learning"
```

The script will append rows to the configured Google Sheet where each row contains:
- Keyword used for search
- Channel ID & title
- Video ID & title
- Detected AI‑tool mentions (comma‑separated)
```

- [ ] **Step 2: Commit README**

```bash
git add README.md
git commit -m "docs: add README for YouTube automation"
```

---

### Task 9: Final Verification & Tag Release

- [ ] **Step 1: Run full test suite**

```bash
pytest -q
```

- [ ] **Step 2: Verify Google Sheet write (manual quick test)**

   1. Populate `.env` with real credentials.
   2. Execute `python tools/run_youtube_automation.py ai`.
   3. Open the sheet and confirm rows appear.

- [ ] **Step 3: Tag a release**

```bash
git tag -a v0.1.0 -m "Initial YouTube automation release"
git push origin v0.1.0
```

- [ ] **Step 4: Commit final plan file** (already committed during each task).

---

**Plan complete and saved to `docs/superpowers/plans/2026-04-08-youtube-automation.md`.**

**Execution options:**
1. **Subagent‑Driven Development** – dispatch a fresh subagent for each task, review after every step (recommended).
2. **Inline Execution** – run the tasks sequentially in the current session using the `superpowers:executing-plans` skill.

Which approach would you like to take?