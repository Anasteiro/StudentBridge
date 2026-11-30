@echo off
chcp 65001 >nul
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0.."
if exist "server\.venv\Scripts\python.exe" (set "PY=server\.venv\Scripts\python.exe") else (set "PY=python")
echo.
echo  ====================================================
echo   SignBridge - keeping up with the speaker, and the
echo   best 30-60 seconds of each lecture for the demo
echo  ====================================================
if not exist "transcripts\live_*.srt" (
  echo.
  echo   No live recordings yet. Translate a lecture with the extension first.
  pause & exit /b 1
)
(for %%f in (transcripts\live_*.srt) do (
  echo.
  echo ##### %%~nxf
  "%PY%" tools\catchup.py --srt "%%f"
  echo.
  "%PY%" tools\best_window.py --srt "%%f"
)
echo.
echo ##### Signs to add next
"%PY%" tools\worklist.py
) > catchup_measured.txt 2>&1
type catchup_measured.txt
echo.
echo  Everything is in catchup_measured.txt and worklist_signs.txt - send both.
pause
