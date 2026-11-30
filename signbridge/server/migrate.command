#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
PY=server/.venv/bin/python; [ -x "$PY" ] || PY=python3
echo "SignBridge - set up the quality gate (Phase 1)"
echo "Every sign that plays today keeps playing (as unreviewed). Close SignBridge first."
"$PY" tools/migrate_lexicon.py
read -r -p "Set it up now? A backup is taken first. (y/n): " C
case "$C" in
  [yY]*) "$PY" tools/migrate_lexicon.py --apply ;;
  *) echo "Nothing changed. (Type y to set it up.)" ;;
esac
echo "To undo later: python3 tools/migrate_lexicon.py --rollback"
read -r -p "Press Enter to close." _
