@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo.
echo  UniBridge setup - this installs everything UniBridge needs (2-5 minutes).
echo.
set PY=
for %%v in (3.12 3.11 3.13) do if not defined PY (py -%%v --version >nul 2>nul && set "PY=py -%%v")
if not defined PY set PY=python
%PY% --version >nul 2>nul || (
  echo  Python was not found. Install Python 3.11 or newer from https://www.python.org/downloads/
  echo  and tick "Add python.exe to PATH" on the first screen. Then run setup.bat again.
  pause & exit /b 1
)
if not exist .venv ( %PY% -m venv .venv || (echo Could not create the environment & pause & exit /b 1) )
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip >nul
python -m pip install -r requirements-dev.txt || (echo Install failed - check your internet connection & pause & exit /b 1)
if not exist settings.txt copy settings.example.txt settings.txt >nul
echo.
echo  Installing the offline Greek voice (optional, continues if it fails)...
call "%~dp0setup_voice.bat"
python ..\tools\make_samples.py
echo.
echo  Checking that everything works...
python -m pytest -q
echo.
echo  Done. Next: double-click llm.bat once (installs the Greek AI model), then start.bat.
pause
