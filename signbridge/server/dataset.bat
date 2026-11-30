@echo off
chcp 65001 >nul
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0.."
if exist "server\.venv\Scripts\python.exe" (set "PY=server\.venv\Scripts\python.exe") else (set "PY=python")
echo.
echo  ====================================================
echo   SignBridge - what is inside a sign dataset
echo  ====================================================
set "SRC=%~1"
if "%SRC%"=="" (
  echo.
  echo   Drag the dataset folder into this window and press Enter:
  set /p "SRC=  "
)
"%PY%" tools\dataset_report.py "%SRC%"
echo.
echo  Send dataset_report.txt - NOT the dataset itself.
pause
