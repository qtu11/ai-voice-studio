@echo off
title AI Voice Studio - Frontend
color 0B
echo.
echo ========================================
echo    AI VOICE STUDIO - FRONTEND SERVER
echo ========================================
echo.
echo Starting Frontend on http://127.0.0.1:3002
echo Studio Page: http://127.0.0.1:3002/vi/studio
echo.
cd ai-voice-studio
npm run dev -- --port 3002 --hostname 127.0.0.1
pause

