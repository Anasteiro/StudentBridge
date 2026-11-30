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
echo   SignBridge - old matcher vs new matcher
echo  ====================================================
echo.
echo    Paste the link of a Greek lecture you have NOT used before
echo    (a different subject and a different speaker is best).
echo.
set "URL="
set /p "URL=  Link: "
if "!URL!"=="" goto done
echo.
"%PY%" tools\compare_matchers.py --youtube "!URL!" --out disagreements.txt
echo.
echo  ====================================================
echo   Open disagreements.txt in Notepad. For each line write
echo   OLD or NEW inside the brackets: who gave the right sign.
echo   Then send me that file.
echo  ====================================================
:done
pause
