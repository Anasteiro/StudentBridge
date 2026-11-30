@echo off
chcp 65001 >nul
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0.."
if exist "server\.venv\Scripts\python.exe" (set "PY=server\.venv\Scripts\python.exe") else (set "PY=python")
echo.
echo  ====================================================
echo   SignBridge - what is left to record (and the videos)
echo  ====================================================
"%PY%" tools\record_plan.py
echo.
echo  The list is in record_list.txt (open it with Notepad).
echo  The videos are in the folder to_record\videos.
pause
