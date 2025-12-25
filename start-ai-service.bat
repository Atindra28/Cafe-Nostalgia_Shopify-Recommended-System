@echo off
echo ========================================
echo Starting Python AI Service
echo ========================================
echo.

cd ai-service
call venv\Scripts\activate
echo Starting FastAPI server on port 8000...
echo.
python -m uvicorn app.main:app --reload --port 8000
