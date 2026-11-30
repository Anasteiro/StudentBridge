#!/bin/bash
# SignBridge - local language model (Krikri through Ollama): install check, measurement, proposals.
cd "$(dirname "$0")/.." || exit 1
PY=server/.venv/bin/python; [ -x "$PY" ] || PY=python3
MODEL="${LLM_MODEL:-hf.co/ilsp/Llama-Krikri-8B-Instruct-GGUF}"
echo
echo " ===================================================="
echo "  SignBridge - the language model (Krikri)"
echo " ===================================================="
if ! command -v ollama >/dev/null 2>&1; then
  echo
  echo "  Ollama is not installed. Download it from https://ollama.com/download,"
  echo "  open it once (a llama icon appears at the top of the screen), then run this again."
  read -r -p "  Press Enter to close." _; exit 1
fi
echo
echo "  [1/3] Getting the model (about 5-9 GB the first time, then instant)..."
ollama pull "$MODEL" || { read -r -p "  Download failed. Press Enter to close." _; exit 1; }
echo
echo "  [2/3] Measuring: matcher alone vs matcher + model, on sentences it has never seen."
echo "        A few minutes."
LLM_MODEL="$MODEL" "$PY" tools/eval_glossify.py --split dev | tee llm_measured.txt
echo
echo "  [3/3] Asking the model for new trigger words for our signs."
LLM_MODEL="$MODEL" "$PY" tools/propose_signs.py --out proposals.txt
echo
echo " ===================================================="
echo "  Done. Three files are in the signbridge folder:"
echo "     llm_measured.txt       - the numbers"
echo "     glossify_review.txt    - sentences where the model changed something"
echo "     proposals.txt          - new words for our signs, to tick"
echo "  Send all three, plus a screenshot of this window."
echo " ===================================================="
read -r -p "  Press Enter to close." _
