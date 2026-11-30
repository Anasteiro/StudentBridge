@echo off
chcp 65001 >nul
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0.."
if exist "server\.venv\Scripts\python.exe" (set "PY=server\.venv\Scripts\python.exe") else (set "PY=python")
echo.
echo  ====================================================
echo   SignBridge - switch the quality gate OFF (rollback)
echo  ====================================================
echo.
echo   lexicon.json is moved aside (not deleted). Every poses\^<id^>.json plays again,
echo   exactly as before Phase 1. Recordings added since stay on disk but do not play.
echo   Close SignBridge (start.bat) before you continue.
echo.
set "C="
set /p "C=  Switch the gate off? (y/n): "
set "C1=%C:~0,1%"
if /i "%C1%"=="y" ("%PY%" tools\migrate_lexicon.py --rollback) else (echo   Nothing changed.)
echo.
pause
