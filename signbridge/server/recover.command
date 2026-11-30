#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
PY=server/.venv/bin/python; [ -x "$PY" ] || PY=python3
"$PY" tools/recover_orphans.py
read -r -p "Copy the lines marked 'copy' now? A backup is taken first. (y/n): " C
case "$C" in
  [yY]*) "$PY" tools/recover_orphans.py --apply ;;
  *) echo "Nothing changed. (Type y to copy.)" ;;
esac
read -r -p "Press Enter to close." _
