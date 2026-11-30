#!/bin/bash
# Starts SignBridge on macOS. Keep this window open while you use it.
cd "$(dirname "$0")" || exit 1
if [ ! -d .venv ]; then echo "Run setup.command first."; read -r -p "Press Enter to close." _; exit 1; fi
(sleep 6; open "http://localhost:8000") &
.venv/bin/python app.py
read -r -p "Press Enter to close." _
