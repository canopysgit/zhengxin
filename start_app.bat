@echo off
title Credit Report Processing Tool - Startup
color 0A

echo.
echo ==========================================
echo    Credit Report Processing Tool
echo ==========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.8+ and try again
    pause
    exit /b 1
)

echo [INFO] Python version:
python --version

echo.
echo [1/4] Starting backend service...
cd backend
start "Backend API Server" cmd /k "python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
cd ..

echo [2/4] Waiting for backend to initialize...
timeout /t 5 /nobreak >nul

echo [3/4] Starting frontend service...
cd frontend
start "Frontend Web Server" cmd /k "python -m http.server 3000"
cd ..

echo [4/4] Opening application in browser...
timeout /t 3 /nobreak >nul
start http://localhost:3000/final_app.html

echo.
echo ==========================================
echo    Services Started Successfully!
echo ==========================================
echo.
echo Backend API:    http://localhost:8000
echo Frontend App:   http://localhost:3000/final_app.html
echo API Docs:       http://localhost:8000/docs
echo.
echo [USAGE]
echo 1. Select report type (Personal/Corporate)
echo 2. Upload PDF file
echo 3. Click "Start Processing"
echo 4. View results and export to Feishu
echo.
echo Press any key to close this launcher...
pause >nul
