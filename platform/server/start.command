#!/bin/bash
cd "$(dirname "$0")"
[ -d .venv ] || { echo "Run setup.command first."; read -r; exit 1; }
source .venv/bin/activate
(sleep 2; open http://localhost:8100) &
python app.py
