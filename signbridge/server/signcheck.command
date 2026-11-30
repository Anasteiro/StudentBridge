#!/bin/zsh
# Checks every recorded sign and quarantines the broken ones (never played).
cd "$(dirname "$0")" && .venv/bin/python signcheck.py "$@"
read -r "?Press Enter to close."
