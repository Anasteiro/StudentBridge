@echo off
chcp 65001 >nul
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0.."
if exist "server\.venv\Scripts\python.exe" (set "PY=server\.venv\Scripts\python.exe") else (set "PY=python")
echo.
echo  SignBridge - pack the sign library for the team
echo  (the code is on GitHub; the signs travel as one private zip)
echo.
"%PY%" tools\data_pack.py make
echo.
echo  Upload the zip as described in docs\DATA.md (private GitHub Release or a private Drive folder).
pause
