#!/usr/bin/env bash
# ----------------------------------------------------------
# Notify the user whenever a new file is created in $DIR
# ----------------------------------------------------------

DIR="${1:-.}"                 # directory to watch (default = current)

# Make sure the required programs exist
command -v inotifywait >/dev/null || { echo "install inotify-tools first"; exit 1; }
command -v notify-send >/dev/null || { echo "install libnotify-bin first"; exit 1; }

# Normalise the path
DIR="$(realpath "$DIR")"
echo "Watching for new files in: $DIR"

# –e create = file created, –m = monitor continuously, –r = recurse
inotifywait -m -r -e create --format '%w%f' "$DIR" |
while read -r NEWFILE; do
    # Skip temporary files that some editors create (e.g., Vim swap)
    [[ "$NEWFILE" =~ \.sw[px]$ ]] && continue

    # Send a desktop notification
    notify-send "New file added" "File: $(basename "$NEWFILE")"
    echo "[$(date '+%H:%M:%S')] New file: $NEWFILE"
    sleep 5
    uv run ocr.py
done