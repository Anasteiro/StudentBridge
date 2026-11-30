@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0.."

rem Uses the project's own virtual environment, where yt-dlp and Whisper actually live.
if exist "server\.venv\Scripts\python.exe" (
  set "PY=server\.venv\Scripts\python.exe"
) else (
  set "PY=python"
  echo.
  echo   WARNING: server\.venv not found, falling back to plain python.
  echo   If this fails, run server\setup.bat first.
)

echo.
echo  ====================================================
echo   SignBridge - how much can the character actually do
echo  ====================================================
echo.
echo  STEP 1 of 2: a quick check on the built-in test file.
echo  (no internet needed, takes a second)
echo.
"%PY%" tools\benchmark.py --srt tools\testdata\sample_el.srt
echo.
echo  ----------------------------------------------------
echo.
echo  STEP 2 of 2: a real Greek lecture.
echo.
echo    Open YouTube, find a Greek lecture or podcast,
echo    copy the link from the address bar, and paste it below.
echo    A PLAYLIST or a CHANNEL link is better than one video.
echo.
echo    Paste: right-click in this window, or Ctrl+V.
echo    Press Enter on an empty line to stop here instead.
echo.
set "URL="
set /p "URL=  Link: "
if "!URL!"=="" goto done

echo.
echo  [1/2] Reading its Greek subtitles and ranking the missing words...
echo.
"%PY%" tools\vocab_mine.py --youtube "!URL!" --out worklist.json
echo.
echo  [2/2] Downloading the audio and running it through our own Whisper.
echo        This is the slow one - a long video can take several minutes.
echo.
"%PY%" tools\benchmark.py --youtube "!URL!" --json measured.json

:done
echo.
echo  ====================================================
echo   Finished.
echo.
echo   Two files were written into the signbridge folder:
echo      worklist.json   - which signs to add first
echo      measured.json   - the four numbers
echo   Send both, plus a screenshot of this window.
echo  ====================================================
echo.
pause
