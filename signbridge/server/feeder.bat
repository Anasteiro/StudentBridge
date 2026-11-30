@echo off
chcp 65001 >nul
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0"
if not exist .venv (echo Run setup.bat first. & pause & exit /b 1)
echo Starting SignBridge and opening the sign-data feeder page in 8 seconds (own Chrome window that keeps working in the background)...
echo Keep this window open. The page: http://localhost:8000/feeder
start "" cmd /c open_feeder.bat
.venv\Scripts\python app.py
pause
