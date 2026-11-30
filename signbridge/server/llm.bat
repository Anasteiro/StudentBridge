@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0.."
if exist "server\.venv\Scripts\python.exe" (set "PY=server\.venv\Scripts\python.exe") else (set "PY=python")
if "%LLM_MODEL%"=="" set "LLM_MODEL=hf.co/ilsp/Llama-Krikri-8B-Instruct-GGUF"
echo.
echo  ====================================================
echo   SignBridge - the language model (Krikri)
echo  ====================================================
where ollama >nul 2>nul
if errorlevel 1 (
  echo.
  echo   Ollama is not installed. Download it from https://ollama.com/download,
  echo   install it, then run this again.
  pause & exit /b 1
)
echo.
echo  [1/3] Getting the model ^(about 5-9 GB the first time, then instant^)...
ollama pull %LLM_MODEL% || (echo Download failed. & pause & exit /b 1)
echo.
echo  [2/3] Measuring: matcher alone vs matcher + model, on sentences it has never seen.
"%PY%" tools\eval_glossify.py --split dev > llm_measured.txt
type llm_measured.txt
echo.
echo  [3/3] Asking the model for new trigger words for our signs.
"%PY%" tools\propose_signs.py --out proposals.txt
echo.
echo  ====================================================
echo   Done. Send llm_measured.txt, glossify_review.txt and
echo   proposals.txt, plus a screenshot of this window.
echo  ====================================================
pause
