@echo off
REM Script khởi động toàn bộ hệ thống AI Voice Studio

echo ========================================
echo   AI Voice Studio - Startup Script
echo ========================================
echo.

REM Kiểm tra Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found! Please install Python 3.10+
    pause
    exit /b 1
)

REM Kiểm tra Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js not found! Please install Node.js 18+
    pause
    exit /b 1
)

echo [INFO] Checking dependencies...
echo.

REM Kiểm tra pip packages
echo [INFO] Checking Python packages...
python -c "import fastapi" >nul 2>&1
if errorlevel 1 (
    echo [WARNING] FastAPI not installed. Installing...
    pip install -r requirements.txt
)

echo [INFO] Checking Node packages...
if not exist "..\ai-voice-studio\node_modules\" (
    echo [WARNING] Node modules not installed. Installing...
    cd ..\ai-voice-studio
    call npm ci
    cd ..\ai-voice-backend
)

echo.
echo ========================================
echo   Starting Services
echo ========================================
echo.

REM Tạo thư mục cần thiết
if not exist "static" mkdir static
if not exist "static\output" mkdir static\output
if not exist "static\subtitles" mkdir static\subtitles
if not exist "static\pipeline" mkdir static\pipeline
if not exist "data" mkdir data
if not exist "data\pipeline" mkdir data\pipeline
if not exist "data\voice_samples" mkdir data\voice_samples

echo [INFO] Starting Backend (Port 8000)...
start "AI Voice Studio - Backend" cmd /k "python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload --limit-max-requests 1000"

timeout /t 3 /nobreak >nul

echo [INFO] Starting Frontend (Port 3000)...
start "AI Voice Studio - Frontend" cmd /k "cd ..\ai-voice-studio && npm run dev"

echo.
echo ========================================
echo   Services Started!
echo ========================================
echo.
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:3000
echo API Docs: http://localhost:8000/docs
echo.
echo Press any key to open in browser...
pause >nul

start http://localhost:3000

echo.
echo [INFO] To stop all services, close the terminal windows.
echo.

