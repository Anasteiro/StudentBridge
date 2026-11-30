#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
PY=server/.venv/bin/python; [ -x "$PY" ] || PY=python3
echo "SignBridge - FINAL test of the language model, on sentences never looked at. Run it ONCE."
"$PY" tools/eval_glossify.py --split test --review glossify_review_TEST.txt | tee llm_TEST.txt
read -r -p "Send llm_TEST.txt and glossify_review_TEST.txt. Press Enter to close." _
