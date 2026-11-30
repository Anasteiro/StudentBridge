@echo off
chcp 65001 >nul
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0.."
if exist "server\.venv\Scripts\python.exe" (set "PY=server\.venv\Scripts\python.exe") else (set "PY=python")
echo.
echo  SignBridge - install the team's sign library
echo  Your current signs are copied to server\backups first.
echo.
set "Z="
set /p "Z=  Drag the SignBridge_data_....zip here and press Enter: "
"%PY%" tools\data_pack.py install "%Z%"
echo.
pause
