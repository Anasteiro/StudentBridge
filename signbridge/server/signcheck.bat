@echo off
rem Checks every recorded sign and quarantines the broken ones (never played). Report: signs\meta\signcheck_report.md
cd /d "%~dp0"
.venv\Scripts\python signcheck.py %*
pause
