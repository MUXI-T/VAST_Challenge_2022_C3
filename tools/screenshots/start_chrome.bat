@echo off
setlocal
if "%PUPPETEER_EXECUTABLE_PATH%"=="" (
  echo Please set PUPPETEER_EXECUTABLE_PATH to your Chrome/Edge executable path.
  exit /b 1
)
"%PUPPETEER_EXECUTABLE_PATH%" --headless=new --no-sandbox --disable-gpu --remote-debugging-port=9333 --user-data-dir=%TEMP%\work4-chrome-data
