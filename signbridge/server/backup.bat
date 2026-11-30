@echo off
chcp 65001 >nul
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0.."
if exist "server\.venv\Scripts\python.exe" (set "PY=server\.venv\Scripts\python.exe") else (set "PY=python")
echo.
echo  ====================================================
echo   SignBridge - backup of your signs
echo  ====================================================
echo.
echo   1 = keep a copy now      2 = list copies      3 = put the newest copy back
set "C="
set /p "C=  Choose (1/2/3): "
if "%C%"=="2" ("%PY%" tools\backup_signs.py --list) else if "%C%"=="3" ("%PY%" tools\backup_signs.py --restore) else ("%PY%" tools\backup_signs.py)
echo.
pause
