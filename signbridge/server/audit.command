#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
PY=server/.venv/bin/python; [ -x "$PY" ] || PY=python3
echo "SignBridge - library check (reads only, changes nothing)"
"$PY" tools/audit_library.py --out audit_out
echo; echo "Full report: audit_out/audit.md   (send me audit_out/audit.json)"
read -r -p "Press Enter to close." _
