@echo off
rem Starts all of StudentBridge on Windows: SignBridge (port 8000) in its own window, then the platform (port 8100).
rem Double-click it. Close the two black windows to stop.
chcp 65001 >nul
cd /d "%~dp0"
if not exist platform\server\.venv (echo Run setup.bat first. & pause & exit /b 1)
rem If SignBridge ever exits on its own (e.g. a GPU driver crash, seen under heavy GPU load), it is
rem started again within 3 s, up to 20 times. Closing its window stops it for good.
if exist signbridge\server\.venv (
  start "SignBridge" /d "%~dp0signbridge\server" cmd /q /c "set PYTHONIOENCODING=utf-8&& for /l %%i in (1,1,20) do (.venv\Scripts\python app.py & echo. & echo  SignBridge stopped: starting it again in 3 s. Close this window to stop it. & ping -n 4 127.0.0.1 >nul)"
) else (
  echo SignBridge is not set up: the platform starts without sign language.
)
cd /d "%~dp0platform\server"
call .venv\Scripts\activate.bat
rem Waits until everything answers, prints what works / what is missing (in Greek), then opens the browser.
start "" /b python "%~dp0platform\tools\start_check.py"
python app.py
pause
