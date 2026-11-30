#!/bin/bash
cd "$(dirname "$0")" || exit 1
if [ ! -d .venv ]; then echo "Run setup.command first."; read -r -p "Press Enter to close." _; exit 1; fi
.venv/bin/python selftest.py
