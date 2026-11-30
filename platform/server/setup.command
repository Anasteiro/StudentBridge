#!/bin/bash
# StudentBridge platform setup (macOS / Linux). Called by ../../setup.command; can also be run on its own.
cd "$(dirname "$0")" || exit 1
echo; echo " StudentBridge platform setup (2-5 minutes)."; echo
PY=""
# Prefer a real Python 3.10+; on macOS /usr/bin/python3 is often Apple's 3.9 stub, which is too old.
for c in python3.12 python3.11 python3.13 python3; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)' 2>/dev/null; then PY="$c"; break; fi
done
if [ -z "$PY" ]; then
  echo " Python 3.10+ was not found. Install Python 3.12 from https://www.python.org/downloads/ and run this again."
  [ -t 0 ] && read -r -p "Press Enter to close." _; exit 1
fi
[ -x .venv/bin/python ] || "$PY" -m venv .venv || { echo " Could not create the environment."; [ -t 0 ] && read -r; exit 1; }
.venv/bin/python -m pip install --upgrade pip >/dev/null
.venv/bin/python -m pip install -r requirements-dev.txt || { echo " Install failed: check your internet connection and run it again."; [ -t 0 ] && read -r; exit 1; }
[ -f settings.txt ] || cp settings.example.txt settings.txt
echo; echo " Installing the offline Greek voice (optional, continues if it fails)..."; bash ./setup_voice.command < /dev/null || true
.venv/bin/python ../tools/make_samples.py
echo; echo " Checking that everything works..."; .venv/bin/python -m pytest -q
echo; echo " Done. Optional: llm.command once (local Greek AI model). Then start.command."; [ -t 0 ] && read -r || true
