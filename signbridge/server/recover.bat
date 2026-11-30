@echo off
chcp 65001 >nul
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0.."
if exist "server\.venv\Scripts\python.exe" (set "PY=server\.venv\Scripts\python.exe") else (set "PY=python")
echo.
echo  ====================================================
echo   SignBridge - recover approved orphaned recordings
echo  ====================================================
echo.
"%PY%" tools\recover_orphans.py
echo.
set "C="
set /p "C=  Copy the lines marked 'copy' now? A backup is taken first. (y/n): "
rem Any answer that starts with y counts as yes: y, Y, yes, Yes.
set "C1=%C:~0,1%"
if /i "%C1%"=="y" goto apply
echo   Nothing changed. (Type y to copy.)
goto end
:apply
"%PY%" tools\recover_orphans.py --apply
:end
echo.
pause
