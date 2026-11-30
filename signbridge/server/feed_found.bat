@echo off
chcp 65001 >nul
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0.."
if exist "server\.venv\Scripts\python.exe" (set "PY=server\.venv\Scripts\python.exe") else (set "PY=python")
echo.
echo  ====================================================
echo   SignBridge - prepare the sign videos you found
echo  ====================================================
set "SRC=%~1"
if "%SRC%"=="" (
  echo.
  echo   Drag the folder ^(or the .zip^) with the videos into this window and press Enter:
  set /p "SRC=  "
)
"%PY%" tools\feed_found.py "%SRC%"
echo.
pause
