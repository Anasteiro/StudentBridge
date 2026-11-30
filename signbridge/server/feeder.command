#!/bin/bash
# Starts SignBridge and opens the sign-data feeder page (macOS).
cd "$(dirname "$0")" || exit 1
if [ ! -d .venv ]; then echo "Run setup.command first."; read -r -p "Press Enter to close." _; exit 1; fi
(sleep 8; open "http://localhost:8000/feeder") &
.venv/bin/python app.py
read -r -p "Press Enter to close." _
