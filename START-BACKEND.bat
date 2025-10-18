@echo off
title AI Voice Studio - Backend
color 0A
echo.
echo ========================================
echo    AI VOICE STUDIO - BACKEND SERVER
echo ========================================
echo.
echo Starting Backend on http://127.0.0.1:8000
echo API Documentation: http://127.0.0.1:8000/docs
echo.
cd ai-voice-backend
py -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
pause

