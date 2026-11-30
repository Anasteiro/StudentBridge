@echo off
chcp 65001 >nul
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0.."
if exist "server\.venv\Scripts\python.exe" (set "PY=server\.venv\Scripts\python.exe") else (set "PY=python")
echo.
echo  ====================================================
echo   SignBridge - set up the quality gate (Phase 1)
echo  ====================================================
echo.
echo   Every sign that plays today keeps playing (as "unreviewed").
echo   New recordings will wait for your approval on http://127.0.0.1:8000/review
echo   Close SignBridge (start.bat) before you continue.
echo.
"%PY%" tools\migrate_lexicon.py
echo.
set "C="
set /p "C=  Set it up now? A backup is taken first. (y/n): "
set "C1=%C:~0,1%"
if /i "%C1%"=="y" goto apply
echo   Nothing changed. (Type y to set it up.)
goto end
:apply
"%PY%" tools\migrate_lexicon.py --apply
:end
echo.
echo   To undo later: server\migrate_rollback.bat
pause
