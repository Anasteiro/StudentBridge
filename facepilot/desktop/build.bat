@echo off
rem FacePilot Desktop: build the Windows app. Double-click it, or run from this folder.
rem Result: dist\FacePilot\FacePilot.exe and dist\FacePilot-win64-<version>.zip (unsigned: SmartScreen will warn).
chcp 65001 >nul
setlocal
cd /d "%~dp0"
if not exist .venv (
  py -3.12 -m venv .venv || (echo Python 3.12 is needed. & exit /b 1)
)
.venv\Scripts\python -m pip install -q -r requirements.txt || (echo pip install failed & exit /b 1)
if not exist ..\models\face_landmarker.task (
  echo The face model is missing: run  py -3.12 ..\setup.py  first.
  exit /b 1
)
echo == tests
.venv\Scripts\python -m unittest discover -s tests || (echo Tests failed: not building. & exit /b 1)
echo == build
.venv\Scripts\python -m PyInstaller --noconfirm --clean --windowed --name FacePilot ^
  --add-data "..\models\face_landmarker.task;models" ^
  --collect-data mediapipe --collect-binaries mediapipe ^
  --exclude-module jax --exclude-module jaxlib ^
  app.py || (echo PyInstaller failed & exit /b 1)
echo == privacy scan (no analytics logger may ship, SPEC §10)
.venv\Scripts\python tools_scan.py dist\FacePilot || (echo A binary contains an analytics logger: NOT shipping. & exit /b 1)
echo == smoke test
dist\FacePilot\FacePilot.exe --check
if errorlevel 1 (echo The built app could not load its model. & exit /b 1)
for /f %%v in ('.venv\Scripts\python -c "import app; print(app.VERSION)"') do set VER=%%v
powershell -NoProfile -Command "Compress-Archive -Force -Path dist\FacePilot -DestinationPath dist\FacePilot-win64-%VER%.zip"
echo.
echo Done: dist\FacePilot-win64-%VER%.zip
endlocal
