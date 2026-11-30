#!/bin/bash
# SignBridge setup for macOS. Double-click this file (or run it in Terminal).
cd "$(dirname "$0")" || exit 1
echo "Looking for Python 3.10 or newer..."
PY=""
for c in python3.13 python3.12 python3.11 python3.10 python3; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)' 2>/dev/null; then PY="$c"; break; fi
done
if [ -z "$PY" ]; then
  echo ""
  echo "Python 3.10+ was not found. Install Python 3.12 from https://www.python.org/downloads/macos/ and run this again."
  read -r -p "Press Enter to close." _; exit 1
fi
echo "Using $($PY --version). Creating the environment..."
"$PY" -m venv .venv || { echo "Could not create the environment."; read -r -p "Press Enter to close." _; exit 1; }
.venv/bin/python -m pip install --upgrade pip
echo "Installing packages (takes a few minutes)..."
.venv/bin/pip install -U -r requirements.txt -r requirements-dev.txt || { echo "Package install failed. Run it again; if it still fails, copy this window into an issue."; read -r -p "Press Enter to close." _; exit 1; }
if ! command -v deno >/dev/null 2>&1 && ! command -v node >/dev/null 2>&1; then
  if command -v brew >/dev/null 2>&1; then
    echo "YouTube needs Deno. Installing it with Homebrew..."
    brew install deno
  else
    echo "YouTube needs Deno. Install it from https://deno.com (or install Homebrew first), then run this again."
  fi
fi
echo ""
echo "Done! Now start.command"
[ -t 0 ] && read -r -p "Press Enter to close." _ || true
