@echo off
chcp 65001 >nul
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0.."
if exist "server\.venv\Scripts\python.exe" (set "PY=server\.venv\Scripts\python.exe") else (set "PY=python")
echo.
echo  ====================================================
echo   SignBridge - FINAL test of the language model
echo   on sentences that were never looked at. Run it ONCE.
echo  ====================================================
echo.
"%PY%" tools\eval_glossify.py --split test --review glossify_review_TEST.txt > llm_TEST.txt
type llm_TEST.txt
echo.
echo  Send llm_TEST.txt and glossify_review_TEST.txt.
pause
