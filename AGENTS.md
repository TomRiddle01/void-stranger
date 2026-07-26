# AGENTS.md

## What this repo is

Screenshot catalog for the game "Void Stranger" on muOS handheld devices. OCR extracts level codes from screenshots, organizes them into `web/levels/Bxxx/`, and deploys a static gallery to GitHub Pages.

## Run

```bash
# Process screenshots (reads from ~/Pictures/muosScreenshots/)
uv run ocr.py

# Watch for new screenshots and auto-process
./watch_folder.sh
```

Requires system packages: `tesseract-ocr`, `inotify-tools`, `libnotify-bin`.

## Key files

- `ocr.py` — main pipeline: crop → black-pixel count → lookup_table → file copy
- `lookup_table/` — maps pixel counts to characters (B, 0-9, #, ?)
- `web/level_overview/overview.html` — static gallery (vanilla HTML/JS)
- `.github/workflows/static.yml` — deploys `web/` to GitHub Pages on push to `master`

## Conventions

- Python managed with **uv** (not pip). Lockfile: `uv.lock`. Python 3.11.
- No tests, no linting, no CI build steps.
- `web/` is the deploy artifact — edits here go live on push to `master`.
