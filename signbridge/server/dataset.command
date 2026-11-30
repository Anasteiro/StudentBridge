#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
PY=server/.venv/bin/python; [ -x "$PY" ] || PY=python3
read -r -p "Drag the dataset folder here and press Enter: " SRC
"$PY" tools/dataset_report.py "${SRC//\'/}"
read -r -p "Send dataset_report.txt (not the dataset). Press Enter to close." _
