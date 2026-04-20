@echo off
REM Start Quiz App with Automatic Monitoring System

echo.
echo ========================================
echo  Autism Quiz App - Automatic Monitor
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    pause
    exit /b 1
)

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt -q

REM Start the Flask server in the background
echo.
echo Starting Quiz Server...
start "" python quiz_server.py

REM Wait for server to start
timeout /t 2 /nobreak

REM Open the quiz app in default browser
echo.
echo Opening Quiz App in browser...
timeout /t 1 /nobreak
start http://localhost:8000/index.html

REM Start local web server for the quiz app
echo.
echo Starting Web Server on http://localhost:8000
python -m http.server 8000

pause
