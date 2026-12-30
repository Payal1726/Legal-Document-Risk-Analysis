@echo off
echo ========================================================
echo  Starting LexiRisk Shared FastAPI Backend on port 8000
echo ========================================================
cd /d "%~dp0backend"
set PYTHONPATH=%cd%
..\backend\venv\Scripts\uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
pause

