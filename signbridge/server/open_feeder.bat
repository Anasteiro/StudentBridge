@echo off
rem Opens the feeder page in its own Chrome window with background throttling switched OFF, so the
rem job keeps full speed when the window is minimised, covered, on another desktop, or the screen is off.
rem Uses a separate Chrome profile (nothing of yours is touched). Falls back to your normal browser.
timeout /t 8 /nobreak >nul
set "CHROME="
for %%P in ("%ProgramFiles%\Google\Chrome\Application\chrome.exe" "%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe" "%LocalAppData%\Google\Chrome\Application\chrome.exe") do if exist %%P set "CHROME=%%~P"
if not defined CHROME (
  start http://localhost:8000/feeder
  exit /b
)
start "" "%CHROME%" --user-data-dir="%LocalAppData%\SignBridgeFeeder" --no-first-run --no-default-browser-check --new-window --disable-background-timer-throttling --disable-renderer-backgrounding --disable-backgrounding-occluded-windows --disable-features=CalculateNativeWinOcclusion --autoplay-policy=no-user-gesture-required http://localhost:8000/feeder
