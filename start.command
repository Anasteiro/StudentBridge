#!/bin/bash
# Starts all of StudentBridge on macOS: SignBridge (port 8000) in the background, then the platform (port 8100).
# Keep this window open while you use it; closing it stops both.
cd "$(dirname "$0")" || exit 1
[ -d platform/server/.venv ] || { echo "Run setup.command first."; read -r -p "Press Enter to close." _; exit 1; }
SIGN_PID=""
if [ -d signbridge/server/.venv ]; then
  (cd signbridge/server && exec .venv/bin/python app.py) &
  SIGN_PID=$!
else
  echo "SignBridge is not set up: the platform starts without sign language."
fi
trap '[ -n "$SIGN_PID" ] && kill "$SIGN_PID" 2>/dev/null' EXIT
# Waits until everything answers, prints what works / what is missing (in Greek), then opens the browser.
(platform/server/.venv/bin/python platform/tools/start_check.py) &
cd platform/server && .venv/bin/python app.py
