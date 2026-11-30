@echo off
chcp 65001 >nul
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0"
echo Creating Python environment...
set PY=
for %%v in (3.12 3.11 3.13) do if not defined PY (py -%%v --version >nul 2>nul && set "PY=py -%%v")
if not defined PY set PY=python
if not exist .venv ( %PY% -m venv .venv || (echo. & echo Python not found. Install Python 3.12 from python.org. & pause & exit /b 1) )
echo Installing packages (takes a few minutes)...
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\pip install -U -r requirements.txt -r requirements-dev.txt || (echo. & echo Package install FAILED. Check that Python is 3.12: .venv\Scripts\python --version & pause & exit /b 1)
echo.
where nvidia-smi >nul 2>nul && (
  echo NVIDIA graphics card found: installing GPU libraries for accurate recognition, about 1.5 GB...
  .venv\Scripts\pip install -U "nvidia-cublas-cu12==12.9.2.10" "nvidia-cudnn-cu12==9.*"
)
echo.
where deno >nul 2>nul || where node >nul 2>nul || (
  echo YouTube needs Deno. Installing it with winget...
  winget install --id DenoLand.Deno -e --accept-source-agreements --accept-package-agreements
  echo If that failed, install Deno from https://deno.com and run setup.bat again.
)
echo Done! Now double-click start.bat
pause
