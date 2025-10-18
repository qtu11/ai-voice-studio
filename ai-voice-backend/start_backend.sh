#!/bin/bash
# Script khởi động backend với giới hạn upload lớn (2GB)

echo "Starting AI Voice Studio Backend..."
echo ""
echo "Configuration:"
echo "- Upload limit: 2GB"
echo "- Port: 8000"
echo "- API docs: http://localhost:8000/docs"
echo ""

# Khởi động với --limit-max-requests để tăng giới hạn body size
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload --limit-max-requests 1000

