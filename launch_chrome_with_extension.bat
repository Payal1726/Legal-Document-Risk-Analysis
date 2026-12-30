@echo off
echo ===================================================================
echo  Launching Google Chrome with LexiRisk Extension automatically loaded
echo ===================================================================
set EXT_PATH=%~dp0chrome-extension
start "" "C:\Program Files\Google\Chrome\Application\chrome.exe" --load-extension="%EXT_PATH%" "http://localhost:5173"
echo Chrome launched with LexiRisk extension and Web App at http://localhost:5173
pause

