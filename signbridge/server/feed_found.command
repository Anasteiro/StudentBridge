#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
PY=server/.venv/bin/python; [ -x "$PY" ] || PY=python3
read -r -p "Drag the folder (or .zip) with the videos here and press Enter: " SRC
"$PY" tools/feed_found.py "${SRC//\'/}"
read -r -p "Press Enter to close." _
