#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
PY=server/.venv/bin/python; [ -x "$PY" ] || PY=python3
"$PY" tools/record_plan.py
read -r -p "List in record_list.txt, videos in to_record/videos. Press Enter to close." _
