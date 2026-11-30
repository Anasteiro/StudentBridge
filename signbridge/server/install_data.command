#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
PY=server/.venv/bin/python; [ -x "$PY" ] || PY=python3
echo "SignBridge - install the team's sign library (your current signs are backed up first)"
read -r -p "Drag the SignBridge_data_....zip here and press Enter: " Z
Z="${Z%\"}"; Z="${Z#\"}"; Z="${Z%\'}"; Z="${Z#\'}"; Z="${Z% }"; Z="${Z//\\ / }"
"$PY" tools/data_pack.py install "$Z"
read -r -p "Press Enter to close." _
