@echo off
echo ========================================================
echo  Starting LexiRisk Complete Multiplatform System
echo ========================================================

echo 1. Starting FastAPI Backend on port 8000...
start "LexiRisk Backend" cmd /k "cd /d %~dp0backend && set PYTHONPATH=%cd% && .\venv\Scripts\uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"

timeout /t 3 /nobreak >nul

echo 2. Starting React Web App on port 5173...
start "LexiRisk Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"

timeout /t 4 /nobreak >nul

echo 3. Launching Google Chrome with Extension automatically loaded...
set EXT_PATH=%~dp0chrome-extension
start "" "C:\Program Files\Google\Chrome\Application\chrome.exe" --load-extension="%EXT_PATH%" "http://localhost:5173"

echo ========================================================
echo  All systems running!
echo  Web App: http://localhost:5173
echo  Backend: http://localhost:8000
echo ========================================================
pause

