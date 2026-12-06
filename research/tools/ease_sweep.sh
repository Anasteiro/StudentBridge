#!/bin/sh
# Finger-easing sweep on a fixed clip sample (research/ease_ids.txt). Run from signbridge/.
PY=/c/Users/aanas/studentbridge/signbridge/server/.venv/Scripts/python.exe
IDS=$(cat ../research/ease_ids.txt)
for v in base 1e-12 1e-16 1e-22; do
  if [ $v = base ]; then CFG=""; else CFG="{\"hand_ease\": $v}"; fi
  PYTHONIOENCODING=utf-8 $PY tools/eval/fidelity.py --replay-library server/signs --run ease_$v --ids "$IDS" ${CFG:+--cfg "$CFG"} 2>&1 | tail -1
done
