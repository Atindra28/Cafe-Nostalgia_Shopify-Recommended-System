@echo off
echo ========================================
echo Shopify AI Analytics - Quick Start
echo ========================================
echo.

echo Checking prerequisites...
echo.

echo [1/4] Checking Node.js...
node --version
if %errorlevel% neq 0 (
    echo ERROR: Node.js not found! Please install from nodejs.org
    pause
    exit /b 1
)

echo [2/4] Checking Python...
python --version
if %errorlevel% neq 0 (
    echo ERROR: Python not found! Please install from python.org
    pause
    exit /b 1
)

echo.
echo ========================================
echo Prerequisites OK! Ready to set up.
echo ========================================
echo.
echo IMPORTANT: Before continuing, make sure you have:
echo   1. Edited shopify-analytics-api/.env with your GEMINI_API_KEY
echo   2. Edited ai-service/.env with your GEMINI_API_KEY
echo.
echo Get your free API key from: https://makersuite.google.com/app/apikey
echo.
pause

echo.
echo [3/4] Installing Node.js dependencies...
cd shopify-analytics-api
call npm install
if %errorlevel% neq 0 (
    echo ERROR: Failed to install Node.js dependencies
    pause
    exit /b 1
)
cd ..

echo.
echo [4/4] Setting up Python environment...
cd ai-service
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)
call venv\Scripts\activate
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install Python dependencies
    pause
    exit /b 1
)
cd ..

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo To run the application:
echo   1. Open TWO terminal windows
echo   2. In Terminal 1: run start-ai-service.bat
echo   3. In Terminal 2: run start-api-gateway.bat
echo.
echo Then test with: test-application.bat
echo.
pause
