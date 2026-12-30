@echo off
echo ========================================================
echo  Starting LexiRisk React Web Application on port 5173
echo ========================================================
cd /d "%~dp0frontend"
npm run dev
pause

