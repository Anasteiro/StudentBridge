#!/bin/bash
cd "$(dirname "$0")"
echo " Optional: installs Docling for much better PDF reading. Large download (2-3 GB). Enter to continue, Ctrl+C to cancel."; read -r
source .venv/bin/activate
python -m pip install -r requirements-docling.txt
echo "Done. Restart start.command."; read -r
