@echo off
chcp 65001 >nul
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0.."
if exist "server\.venv\Scripts\python.exe" (set "PY=server\.venv\Scripts\python.exe") else (set "PY=python")
echo.
echo  Adding the ticked words of proposals_checked.txt to your sign library...
copy /y server\signs\library.json server\signs\library.before_llm.json >nul
"%PY%" tools\propose_signs.py --apply proposals_checked.txt
echo.
echo  (A copy of the old library was kept as server\signs\library.before_llm.json)
pause
