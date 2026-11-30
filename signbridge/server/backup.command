#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
PY=server/.venv/bin/python; [ -x "$PY" ] || PY=python3
echo "1 = keep a copy now   2 = list copies   3 = put the newest copy back"
read -r -p "Choose (1/2/3): " C
case "$C" in 2) "$PY" tools/backup_signs.py --list;; 3) "$PY" tools/backup_signs.py --restore;; *) "$PY" tools/backup_signs.py;; esac
read -r -p "Press Enter to close." _
