@echo off
echo ==========================================
echo Starting Login Anomaly Detection System
echo ==========================================
echo.

:: Start Backend Server
echo [1/2] Starting Backend Server...
start "Backend Server" cmd /k "cd backend && python app.py"
timeout /t 3 /nobreak >nul

:: Start Frontend Server
echo [2/2] Starting Frontend Server...
start "Frontend Server" cmd /k "python serve_frontend.py"

echo.
echo ==========================================
echo Both servers are starting!
echo ==========================================
echo.
echo Backend:  http://localhost:5000
echo Frontend: http://localhost:8080
echo.
echo Open http://localhost:8080/login.html in your browser
echo.
echo Press any key to close this window...
pause >nul
