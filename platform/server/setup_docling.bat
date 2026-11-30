@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo  Optional: installs Docling for much better PDF reading. Large download (2-3 GB). Ctrl+C to cancel.
pause
call .venv\Scripts\activate.bat
python -m pip install -r requirements-docling.txt
echo Done. Restart start.bat.
pause
