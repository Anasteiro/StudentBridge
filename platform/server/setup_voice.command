#!/bin/bash
cd "$(dirname "$0")"
echo " Installs the offline Greek voice (about 70 MB)."
source .venv/bin/activate
python -m pip install -r requirements-voice.txt || { echo "Voice install failed"; read -r; exit 1; }
mkdir -p voices
python -m piper.download_voices el_GR-rapunzelina-medium --download-dir voices || { echo "Voice download failed"; read -r; exit 1; }
echo " Done. Restart start.command."
