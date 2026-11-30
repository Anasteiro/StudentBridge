#!/bin/bash
cd "$(dirname "$0")"
echo; echo " Installs the Greek language model Krikri (about 5 GB, one time) into Ollama."; echo
command -v ollama >/dev/null || { echo " Install Ollama from https://ollama.com/download , open it once, then run this again."; open https://ollama.com/download; read -r; exit 1; }
ollama pull hf.co/ilsp/Llama-Krikri-8B-Instruct-GGUF || { echo "Download failed"; read -r; exit 1; }
source .venv/bin/activate
echo; echo " Testing the model on Greek examples..."; python ../tools/llm_check.py; read -r
