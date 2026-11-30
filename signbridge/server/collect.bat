@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0.."
if exist "server\.venv\Scripts\python.exe" (
  set "PY=server\.venv\Scripts\python.exe"
) else (
  set "PY=python"
  echo   WARNING: server\.venv not found, falling back to plain python.
)
echo.
echo  ====================================================
echo   SignBridge - collect 3 lectures for testing
echo  ====================================================
echo.
echo    Pick 3 Greek lectures with DIFFERENT subjects and speakers.
echo    Paste one link at a time (right-click, or Ctrl+V), then Enter.
echo    Leave a line empty to finish early.
echo.
set "L1=" & set "L2=" & set "L3="
set /p "L1=  Link 1: "
set /p "L2=  Link 2: "
set /p "L3=  Link 3: "
set "ARGS="
if not "!L1!"=="" set ARGS=!ARGS! "!L1!"
if not "!L2!"=="" set ARGS=!ARGS! "!L2!"
if not "!L3!"=="" set ARGS=!ARGS! "!L3!"
if "!ARGS!"=="" goto done
echo.
echo  This takes a while (about 10 minutes per hour of lecture). You can leave it.
echo.
"%PY%" tools\collect_transcripts.py !ARGS! --out transcripts
echo.
echo  ====================================================
echo   Done. Send me every .txt file inside the
echo   signbridge\transcripts folder.
echo  ====================================================
:done
pause
