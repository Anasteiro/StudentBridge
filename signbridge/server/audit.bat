@echo off
chcp 65001 >nul
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0.."
if exist "server\.venv\Scripts\python.exe" (set "PY=server\.venv\Scripts\python.exe") else (set "PY=python")
echo.
echo  ====================================================
echo   SignBridge - library check (reads only, changes nothing)
echo  ====================================================
echo.
"%PY%" tools\audit_library.py --out audit_out
echo.
echo  Full report: audit_out\audit.md   (send me audit_out\audit.json)
echo.
pause
