# Workflow: Initialize Project

This workflow sets up the basic project structure for the YT‑ANALYSIS repository.

## Steps
1. Ensure the required directories exist:
   - `workflows/`
   - `tools/`
   - `.tmp/`
2. Create a placeholder `.env` file for environment variables.
3. Add a `.gitignore` to exclude temporary and secret files.

## Notes
- All scripts should be placed under `tools/`.
- SOPs (Standard Operating Procedures) should be written as markdown files in `workflows/`.
- Temporary data should be stored in `.tmp/` and can be regenerated.
