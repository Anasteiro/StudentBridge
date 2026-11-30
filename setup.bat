@echo off
rem StudentBridge one-time setup on Windows. Double-click it.
chcp 65001 >nul
cd /d "%~dp0"
echo == StudentBridge setup ==
git config core.longpaths true 2>nul
set PYOK=
for %%v in (3.12 3.11 3.13) do if not defined PYOK (py -%%v --version >nul 2>nul && set "PYOK=%%v")
if not defined PYOK (
  echo.
  echo  Python 3.12 is missing. Install it from https://www.python.org/downloads/release/python-31210/
  echo  ^(Windows installer 64-bit^), tick "Add python.exe to PATH", then run setup.bat again.
  pause & exit /b 1
)
echo Using Python %PYOK%
set NODEOK=
where node >nul 2>nul && set NODEOK=1
if not defined NODEOK echo  Node.js not found: FacePilot in the browser will be skipped ^(optional; install Node.js LTS and run setup.bat again to add it^).
echo.
echo == 1/4 ClearNotes / platform ==
call "%~dp0platform\server\setup.bat" < nul
cd /d "%~dp0"
echo.
echo == 2/4 SignBridge ==
call "%~dp0signbridge\server\setup.bat" < nul
cd /d "%~dp0"
echo.
echo == 3/4 FacePilot ==
if defined NODEOK (
  pushd "%~dp0signbridge\avatar-src"
  call npm install --silent
  popd
  py -%PYOK% "%~dp0facepilot\setup.py"
) else (
  echo  skipped ^(no Node.js^)
)
echo.
echo == 4/4 Check ==
if exist "%~dp0platform\server\.venv\Scripts\python.exe" (
  "%~dp0platform\server\.venv\Scripts\python.exe" "%~dp0platform\tools\setup_check.py"
) else (
  py -%PYOK% "%~dp0platform\tools\setup_check.py"
)
echo.
echo Next: double-click start.bat   ^(step by step: docs\RUNBOOK.md^)
pause
