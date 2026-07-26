# AGENTS.md

## What this repo is

Screenshot catalog for the game "Void Stranger" on muOS handheld devices. OCR extracts level codes from screenshots, organizes them into `web/levels/Bxxx/`, and deploys a static gallery to GitHub Pages.

## Run

```bash
# Process screenshots (reads from ~/Desktop/muosScreenshots/)
uv run ocr.py

# Watch for new screenshots and auto-process
./watch_folder.sh
```

Requires system packages: `tesseract-ocr`, `inotify-tools`, `libnotify-bin`.

## Key files

- `ocr.py` — main pipeline: crop → black-pixel count → lookup_table → file copy
- `lookup_table/` — maps pixel counts to characters (B, 0-9, #, ?)
- `manual_matches/` — B000-B255 subfolders + `extra`, `white`, `dialogue`, `picross`, `art`; drop PNGs here to force-include levels
- `web/index.html` — static gallery (vanilla HTML/JS)
- `.github/workflows/static.yml` — deploys `web/` to GitHub Pages on push to `master`

## Conventions

- Python managed with **uv** (not pip). Lockfile: `uv.lock`. Python 3.11.
- No tests, no linting, no CI build steps.
- `web/` is the deploy artifact — edits here go live on push to `master`.
- On each run, `web/levels/` is wiped and rebuilt.
- Manual matches take priority: OCR skips any screenshot whose SHA-256 exists in `manual_matches/`.
