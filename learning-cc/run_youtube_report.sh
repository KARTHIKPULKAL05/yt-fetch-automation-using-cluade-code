#!/usr/bin/env bash
# run_youtube_report.sh
# Orchestrates the YouTube trend report pipeline.
# Usage: ./run_youtube_report.sh

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Ensure required environment variables are loaded (you may source .env)
if [[ -f .env ]]; then
  export $(grep -v '^#' .env | xargs)
fi

echo "Fetching YouTube data..."
python3 tools/fetch_youtube.py

echo "Analyzing data and generating charts..."
python3 tools/analyze_youtube.py

echo "Creating PowerPoint deck..."
python3 tools/generate_pptx.py

echo "Sending email..."
python3 tools/send_email.py

echo "All steps completed successfully."
