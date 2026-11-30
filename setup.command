#!/bin/bash
# StudentBridge one-time setup on macOS and Linux (Ubuntu/Debian). Mac: double-click it. Linux: bash setup.command
# Plain bash on purpose: it ran under zsh only, so on Ubuntu it failed with "print: command not found".
cd "$(dirname "$0")" || exit 1
ok()  { printf '\033[32m✓\033[0m %s\n' "$1"; }
bad() { printf '\033[31m✗\033[0m %s\n' "$1"; }
pause() { [ -t 0 ] && read -r -p "Press Enter to close." _; }
echo "== StudentBridge setup =="
git config core.longpaths true 2>/dev/null

PY=""
for c in python3.12 python3.11 python3.13 python3; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)' 2>/dev/null; then PY="$c"; break; fi
done
if [ -z "$PY" ]; then
  bad "Python 3.10+ is missing."
  if [ "$(uname)" = "Darwin" ]; then echo "  Install Python 3.12 from https://www.python.org/downloads/macos/"
  else echo "  Ubuntu/Debian: sudo apt install python3 python3-venv python3-pip"; fi
  pause; exit 1
fi
if ! "$PY" -c 'import venv, ensurepip' 2>/dev/null; then
  bad "Python can't create environments (the venv module is missing)."
  echo "  Ubuntu/Debian: sudo apt install python3-venv   (or python$("$PY" -c 'import sys;print(f"{sys.version_info[0]}.{sys.version_info[1]}")')-venv), then run this again."
  pause; exit 1
fi
ok "Python: $($PY --version 2>&1)"
NODE=""
command -v node >/dev/null 2>&1 && command -v npm >/dev/null 2>&1 && NODE=1
[ -n "$NODE" ] || echo "  · Node.js not found: FacePilot in the browser will be skipped (optional; install Node.js LTS and run again)."

echo; echo "== 1/4 ClearNotes / platform =="
bash platform/server/setup.command </dev/null && ok "platform" || bad "platform setup failed: read the lines above"

echo; echo "== 2/4 SignBridge =="
bash signbridge/server/setup.command </dev/null && ok "SignBridge" || bad "SignBridge setup failed: read the lines above"

echo; echo "== 3/4 FacePilot =="
if [ -n "$NODE" ]; then
  (cd signbridge/avatar-src && npm install --silent) && "$PY" facepilot/setup.py && ok "FacePilot" || bad "FacePilot setup: see the message above"
else
  echo "  skipped (no Node.js)"
fi

echo; echo "== 4/4 Check =="
if [ -x platform/server/.venv/bin/python ]; then platform/server/.venv/bin/python platform/tools/setup_check.py
else "$PY" platform/tools/setup_check.py; fi
echo; echo "Next: Mac: double-click start.command · Linux: bash start.command   (details: docs/RUNBOOK.md)"
pause
