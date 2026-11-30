@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo  Installs the offline Greek voice (about 70 MB).
call .venv\Scripts\activate.bat
python -m pip install -r requirements-voice.txt || (echo Voice install failed & pause & exit /b 1)
if not exist voices mkdir voices
python -m piper.download_voices el_GR-rapunzelina-medium --download-dir voices || (echo Voice download failed & pause & exit /b 1)
echo  Done. Restart start.bat.
