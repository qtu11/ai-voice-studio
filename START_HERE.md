# 🎯 START HERE - AI Voice Studio

> Hướng dẫn khởi động nhanh nhất cho AI Voice Studio

## ⚡ Khởi động trong 1 lệnh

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

## 🌐 Truy cập ngay

Sau khi script chạy xong, truy cập:

- **Frontend**: http://localhost:3000
- **Backend**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## 🧪 Test ngay

### Test 1: Tạo giọng nói nhanh
1. Truy cập: http://localhost:3000/vi/studio
2. Nhập text: "Xin chào! Đây là thử nghiệm."
3. Click "Tạo giọng nói"
4. Nghe kết quả

### Test 2: Upload file lớn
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

## 🔧 Nếu gặp lỗi

### Lỗi "Python not found"
```bash
# Windows
winget install Python.Python.3.11

# Linux
sudo apt-get install python3.11

# Mac
brew install python@3.11
```

### Lỗi "Node.js not found"
```bash
# Windows
winget install OpenJS.NodeJS

# Linux
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt-get install -y nodejs

# Mac
brew install node@20
```

### Lỗi "Port already in use"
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
```bash
# Backend
cd ai-voice-backend
pip install -r requirements.txt

# Frontend
cd ai-voice-studio
npm install
```

## 📚 Tài liệu chi tiết

| File | Mô tả |
|------|-------|
| [ai-voice-backend/QUICK_START.md](./ai-voice-backend/QUICK_START.md) | Khởi động nhanh |
| [ai-voice-backend/SOLUTION_SUMMARY.md](./ai-voice-backend/SOLUTION_SUMMARY.md) | Tổng hợp giải pháp |
| [ai-voice-backend/README_SETUP.md](./ai-voice-backend/README_SETUP.md) | Hướng dẫn setup chi tiết |
| [ai-voice-backend/README_CELERY.md](./ai-voice-backend/README_CELERY.md) | Celery + Redis |
| [ai-voice-backend/README_XTTS.md](./ai-voice-backend/README_XTTS.md) | Coqui XTTS |
| [ai-voice-backend/TEST_FILE_EXTRACTION.md](./ai-voice-backend/TEST_FILE_EXTRACTION.md) | Test guide |

## 🎯 Tính năng chính

### ✅ Đã triển khai:
- [x] Tạo giọng nói từ văn bản
- [x] Upload file lớn (>1GB)
- [x] Trích xuất văn bản từ PDF, DOCX, TXT, CSV, XLSX
- [x] Dịch tự động
- [x] Xuất phụ đề SRT/VTT
- [x] Lịch sử TTS
- [x] Xử lý song song với Celery + Redis
- [x] Coqui XTTS thật (100% offline)
- [x] Voice cloning
- [x] 17+ ngôn ngữ

### 🚧 Sắp tới:
- [ ] WebSocket streaming
- [ ] Batch processing
- [ ] Voice mixing
- [ ] STT (Speech-to-Text)
- [ ] Dashboard analytics
- [ ] PWA support

## 🎉 Bắt đầu ngay!

```bash
cd ai-voice-backend
start_all.bat  # hoặc ./start_all.sh
```

Sau đó truy cập: http://localhost:3000

---

**Made with ❤️ by AI Voice Studio Team**

