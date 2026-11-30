#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
PY=server/.venv/bin/python; [ -x "$PY" ] || PY=python3
{ for f in transcripts/live_*.srt; do
    echo; echo "##### $(basename "$f")"
    "$PY" tools/catchup.py --srt "$f"; echo
    "$PY" tools/best_window.py --srt "$f"
  done; echo; echo "##### Signs to add next"; "$PY" tools/worklist.py; } 2>&1 | tee catchup_measured.txt
read -r -p "Send catchup_measured.txt. Press Enter to close." _
