@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo.
echo  Installs the Greek language model Krikri (about 5 GB, one time) into Ollama.
echo.
where ollama >nul 2>nul || (
  echo  Ollama is not installed. Download it from https://ollama.com/download , install it, then run llm.bat again.
  start "" https://ollama.com/download
  pause & exit /b 1
)
ollama pull hf.co/ilsp/Llama-Krikri-8B-Instruct-GGUF || (echo Download failed & pause & exit /b 1)
echo.
echo  Testing the model on Greek examples...
call .venv\Scripts\activate.bat
python ..\tools\llm_check.py
pause
