# 🚀 Quick Start - AI Voice Studio

## ⚡ Khởi động nhanh (1 lệnh)

### Windows:
```bash
cd ai-voice-backend
start_all.bat
```

### Linux/Mac:
```bash
cd ai-voice-backend
chmod +x start_all.sh
./start_all.sh
```

Script sẽ tự động:
- ✅ Kiểm tra Python & Node.js
- ✅ Cài đặt dependencies (nếu thiếu)
- ✅ Tạo thư mục cần thiết
- ✅ Khởi động Backend (port 8000)
- ✅ Khởi động Frontend (port 3000)
- ✅ Mở trình duyệt

## 🌐 Truy cập

- **Frontend**: http://localhost:3000
- **Backend**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## 🧪 Test nhanh

### 1. Tạo giọng nói nhanh
1. Truy cập: http://localhost:3000/vi/studio
2. Nhập text: "Xin chào! Đây là thử nghiệm."
3. Click "Tạo giọng nói"
4. Nghe kết quả

### 2. Upload file
1. Click tab "Upload file lớn"
2. Chọn file (TXT, PDF, DOCX, CSV, XLSX)
3. Click "Bắt đầu xử lý"
4. Theo dõi progress bar

## 📋 Yêu cầu hệ thống

### Tối thiểu:
- Python 3.10+
- Node.js 18+
- RAM 8GB
- Disk 10GB

### Khuyến nghị:
- Python 3.11+
- Node.js 20+
- RAM 16GB+
- GPU NVIDIA (cho Real TTS)

## 🔧 Cài đặt thủ công (nếu script không chạy)

### Backend:
```bash
cd ai-voice-backend
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Frontend:
```bash
cd ai-voice-studio
npm ci
npm run dev
```

## 🎯 Chế độ hoạt động

### Development (Mock TTS):
- ✅ Nhanh, không cần GPU
- ✅ Phù hợp test UI/UX
- ❌ Chỉ tạo silence

### Production (Real TTS):
```bash
# Tạo file .env
cd ai-voice-backend
echo "USE_REAL_TTS=true" > .env

# Khởi động Redis
redis-server

# Khởi động Celery Worker
celery -A celery_app worker --loglevel=info --concurrency=2

# Khởi động Backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Khởi động Frontend
cd ../ai-voice-studio
npm run dev
```

## 📚 Tài liệu

- [SOLUTION_SUMMARY.md](./SOLUTION_SUMMARY.md) - Tổng hợp giải pháp
- [README_SETUP.md](./README_SETUP.md) - Hướng dẫn setup chi tiết
- [README_CELERY.md](./README_CELERY.md) - Celery + Redis
- [README_XTTS.md](./README_XTTS.md) - Coqui XTTS
- [TEST_FILE_EXTRACTION.md](./TEST_FILE_EXTRACTION.md) - Test guide

## 🆘 Troubleshooting

### Lỗi "Python not found"
**Fix**: Cài Python 3.10+ từ https://python.org

### Lỗi "Node.js not found"
**Fix**: Cài Node.js 18+ từ https://nodejs.org

### Lỗi "Failed to fetch"
**Fix**: 
1. Kiểm tra backend: http://localhost:8000
2. Đợi 5-10 giây để backend khởi động xong

### Lỗi "Port already in use"
**Fix**: 
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

netstat -ano | findstr :3000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:8000 | xargs kill
lsof -ti:3000 | xargs kill
```

### Lỗi "Module not found"
**Fix**: 
```bash
cd ai-voice-backend
pip install -r requirements.txt

cd ../ai-voice-studio
npm ci
```

## ✅ Checklist

- [ ] Python 3.10+ đã cài
- [ ] Node.js 18+ đã cài
- [ ] Dependencies đã cài
- [ ] Port 8000, 3000 không bị chiếm
- [ ] Backend đang chạy
- [ ] Frontend đang chạy

## 🎉 Kết luận

Sau khi chạy `start_all.bat` hoặc `start_all.sh`, bạn có thể:
- ✅ Tạo giọng nói từ văn bản
- ✅ Upload file lớn (>1GB)
- ✅ Trích xuất văn bản từ PDF, DOCX, TXT, CSV, XLSX
- ✅ Xem lịch sử TTS
- ✅ Xuất phụ đề SRT/VTT

**Made with ❤️ by AI Voice Studio Team**

