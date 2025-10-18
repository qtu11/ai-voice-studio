#!/bin/bash
# Script khởi động toàn bộ hệ thống AI Voice Studio

echo "========================================"
echo "  AI Voice Studio - Startup Script"
echo "========================================"
echo ""

# Kiểm tra Python
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python not found! Please install Python 3.10+"
    exit 1
fi

# Kiểm tra Node.js
if ! command -v node &> /dev/null; then
    echo "[ERROR] Node.js not found! Please install Node.js 18+"
    exit 1
fi

echo "[INFO] Checking dependencies..."
echo ""

# Kiểm tra pip packages
echo "[INFO] Checking Python packages..."
python3 -c "import fastapi" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "[WARNING] FastAPI not installed. Installing..."
    pip install -r requirements.txt
fi

# Kiểm tra Node packages
if [ ! -d "../ai-voice-studio/node_modules" ]; then
    echo "[WARNING] Node modules not installed. Installing..."
    cd ../ai-voice-studio
    npm ci
    cd ../ai-voice-backend
fi

echo ""
echo "========================================"
echo "  Starting Services"
echo "========================================"
echo ""

# Tạo thư mục cần thiết
mkdir -p static/output
mkdir -p static/subtitles
mkdir -p static/pipeline
mkdir -p data/pipeline
mkdir -p data/voice_samples

# Khởi động Backend
echo "[INFO] Starting Backend (Port 8000)..."
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload --limit-max-requests 1000 &
BACKEND_PID=$!

sleep 3

# Khởi động Frontend
echo "[INFO] Starting Frontend (Port 3000)..."
cd ../ai-voice-studio
npm run dev &
FRONTEND_PID=$!
cd ../ai-voice-backend

echo ""
echo "========================================"
echo "  Services Started!"
echo "========================================"
echo ""
echo "Backend:  http://localhost:8000"
echo "Frontend: http://localhost:3000"
echo "API Docs: http://localhost:8000/docs"
echo ""
echo "Backend PID:  $BACKEND_PID"
echo "Frontend PID: $FRONTEND_PID"
echo ""
echo "Press Ctrl+C to stop all services..."
echo ""

# Trap Ctrl+C để dừng tất cả services
trap "kill $BACKEND_PID $FRONTEND_PID; exit" INT

# Đợi
wait

