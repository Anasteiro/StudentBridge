@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist .venv ( echo Run setup.bat first. & pause & exit /b 1 )
call .venv\Scripts\activate.bat
start "" http://localhost:8100
python app.py
pause
