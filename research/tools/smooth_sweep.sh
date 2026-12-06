#!/bin/sh
# Hand smoothing x finger easing on the fixed sample (research/ease_ids.txt). Run from signbridge/.
PY=/c/Users/aanas/studentbridge/signbridge/server/.venv/Scripts/python.exe
IDS=$(cat ../research/ease_ids.txt)
for s in 0.8 1.2; do for e in base 1e-16; do
  if [ $e = base ]; then CFG="{\"hand_smooth\": $s}"; else CFG="{\"hand_smooth\": $s, \"hand_ease\": $e}"; fi
  PYTHONIOENCODING=utf-8 $PY tools/eval/fidelity.py --replay-library server/signs --run sm_${s}_$e --ids "$IDS" --cfg "$CFG" 2>&1 | tail -1
done; done
