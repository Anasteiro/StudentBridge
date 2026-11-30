@echo off
chcp 65001 >nul
set "PYTHONIOENCODING=utf-8"
rem Phase 3 trial: a COMPLETE COPY of SignBridge next to this one (..\signbridge_trial), running on port 8001.
rem Everything the feeder makes in the trial goes into the copy's library. Your real library is never touched.
cd /d "%~dp0.."
set "SRC=%CD%"
for %%I in ("%SRC%\..") do set "TRIAL=%%~fI\signbridge_trial"
echo.
echo  Real project : %SRC%
echo  Trial copy   : %TRIAL%
echo.
echo   1 = start the trial (makes the copy the first time - a few minutes)
echo   2 = report: speed, disk, 3D arms  (send me what it prints)
echo   3 = throw the trial copy away and start over
echo   4 = bring the trial's new signs into your REAL library (backup first; all pending, nothing plays)
echo   5 = review list of the real library: frequent words first, with automatic checks
echo   0 = exit
set "C="
set /p "C=  Choose: "
if "%C%"=="1" goto start
if "%C%"=="2" goto report
if "%C%"=="3" goto reset
if "%C%"=="4" goto import
if "%C%"=="5" goto queue
exit /b 0
:reset
if exist "%TRIAL%" (
  echo  Deleting the trial copy only: %TRIAL%
  rmdir /s /q "%TRIAL%"
)
echo  Done.
pause
exit /b 0
:start
if not exist "%TRIAL%\server\app.py" (
  echo  Making the copy...
  robocopy "%SRC%" "%TRIAL%" /E /NFL /NDL /NJH /NP /XD "%SRC%\eval_runs" "%SRC%\.git" "%SRC%\avatar-src\node_modules" "%SRC%\server\feeder_data" "%SRC%\server\.venv-eval" >nul
  if errorlevel 8 (echo Copy failed. & pause & exit /b 1)
)
if not exist "%TRIAL%\server\.venv" (echo The copy has no .venv - run setup.bat inside %TRIAL%\server first. & pause & exit /b 1)
echo  Starting the TRIAL on http://localhost:8001/feeder  (your normal SignBridge can stay closed or open on 8000)
set "PORT=8001"
set "PHONE_CAMERA=0"
start "" cmd /c "%TRIAL%\server\open_trial.bat"
cd /d "%TRIAL%\server"
.venv\Scripts\python app.py
pause
exit /b 0
:import
if not exist "%TRIAL%\server\signs\lexicon.json" (echo No trial library yet. & pause & exit /b 1)
"%SRC%\server\.venv\Scripts\python.exe" "%SRC%\tools\import_trial.py" "%TRIAL%"
set "Y="
set /p "Y=  Import these now? (a backup is made first) [y/N]: "
if /i "%Y%"=="y" "%SRC%\server\.venv\Scripts\python.exe" "%SRC%\tools\import_trial.py" "%TRIAL%" --apply
pause
exit /b 0
:queue
"%SRC%\server\.venv\Scripts\python.exe" "%SRC%\tools\review_queue.py"
pause
exit /b 0
:report
if not exist "%TRIAL%\server\.venv" (echo No trial yet. & pause & exit /b 1)
"%TRIAL%\server\.venv\Scripts\python.exe" "%TRIAL%\tools\trial_report.py" "%TRIAL%"
pause
exit /b 0
