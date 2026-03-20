@echo off
echo ========================================
echo Login Anomaly Detection System - Startup
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher
    pause
    exit /b 1
)

echo [1/4] Checking Python installation...
python --version

echo.
echo [2/4] Installing dependencies...
cd backend
python -m pip install -r requirements.txt

echo.
echo [3/4] Initializing database...
python init_database.py

echo.
echo [4/4] Starting Flask server...
echo.
echo ========================================
echo Backend server starting on http://localhost:5000
echo Frontend: Open frontend/index.html in your browser
echo ========================================
echo.
python app.py
