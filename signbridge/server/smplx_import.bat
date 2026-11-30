@echo off
chcp 65001 >nul
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0"
if not exist .venv (echo Run setup.bat first. ^& pause ^& exit /b 1)
.venv\Scripts\python smplx_import.py %*
echo.
pause
