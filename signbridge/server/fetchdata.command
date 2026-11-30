#!/bin/bash
# Downloads the sign datasets and unpacks them (macOS).
cd "$(dirname "$0")" || exit 1
if [ ! -d .venv ]; then echo "Run setup.command first."; read -r -p "Press Enter to close." _; exit 1; fi
.venv/bin/python fetch_data.py "$@"
read -r -p "Open the feeder now? [y/N] " go
if [ "$go" = "y" ]; then exec ./feeder.command; fi
