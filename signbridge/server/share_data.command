#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
PY=server/.venv/bin/python; [ -x "$PY" ] || PY=python3
echo "SignBridge - pack the sign library for the team"
"$PY" tools/data_pack.py make
echo "Upload the zip as described in docs/DATA.md (private Release or private Drive folder)."
read -r -p "Press Enter to close." _
