@echo off
title AI Voice Studio - Complete
color 0E
echo.
echo ========================================
echo    AI VOICE STUDIO - STARTING...
echo ========================================
echo.
echo Starting Backend Server...
start "Backend" cmd /k "cd ai-voice-backend && py -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"
timeout /t 5 /nobreak >nul
echo.
echo Starting Frontend Server...
start "Frontend" cmd /k "cd ai-voice-studio && npm run dev -- --port 3002 --hostname 127.0.0.1"
echo.
echo ========================================
echo    SERVERS ARE STARTING!
echo ========================================
echo.
echo Frontend: http://127.0.0.1:3002
echo Backend:  http://127.0.0.1:8000
echo Studio:   http://127.0.0.1:3002/vi/studio
echo API Docs: http://127.0.0.1:8000/docs
echo.
echo Wait 30 seconds, then open: http://127.0.0.1:3002
echo.
pause

