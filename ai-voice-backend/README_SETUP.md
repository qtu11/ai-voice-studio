# 🚀 Hướng dẫn Setup & Chạy AI Voice Studio

## 📋 Tổng quan

AI Voice Studio là nền tảng Text-to-Speech offline hoàn chỉnh với:
- ✅ Xử lý file lớn không giới hạn (>1GB)
- ✅ Hỗ trợ 17+ ngôn ngữ
- ✅ Voice cloning với Coqui XTTS
- ✅ Xử lý song song với Celery + Redis
- ✅ Giao diện 3D hiện đại với Three.js

## 🛠️ Yêu cầu hệ thống

### Tối thiểu:
- **CPU**: 4 cores
- **RAM**: 8GB
- **Disk**: 20GB free space
- **OS**: Windows 10/11, Linux, macOS

### Khuyến nghị:
- **CPU**: 8+ cores
- **RAM**: 16GB+
- **GPU**: NVIDIA RTX 3060+ (8GB VRAM)
- **Disk**: 50GB+ free space (SSD)

## 📦 Cài đặt

### 1. Backend (Python)

```bash
# Clone repository
cd ai-voice-backend

# Tạo virtual environment
python -m venv venv

# Kích hoạt venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Cài đặt dependencies
pip install -r requirements.txt

# Cài đặt Redis (nếu chưa có)
# Windows: https://github.com/microsoftarchive/redis/releases
# Linux: sudo apt-get install redis-server
# Mac: brew install redis
```

### 2. Frontend (Next.js)

```bash
# Clone repository
cd ai-voice-studio

# Cài đặt dependencies
npm ci

# Tạo file .env.local
echo "NEXT_PUBLIC_BACKEND_URL=http://localhost:8000" > .env.local
```

## 🎯 Chế độ hoạt động

### Chế độ 1: Development (Mock TTS)
- ✅ Nhanh, không cần GPU
- ✅ Phù hợp test UI/UX
- ❌ Chỉ tạo silence (không có giọng thật)

```bash
# Backend
cd ai-voice-backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Frontend
cd ai-voice-studio
npm run dev
```

### Chế độ 2: Production (Real TTS)
- ✅ Giọng AI thật với Coqui XTTS
- ✅ Voice cloning
- ✅ Chất lượng cao
- ⚠️ Cần GPU để chạy nhanh

```bash
# 1. Cài đặt Coqui TTS
pip install TTS

# 2. Tạo file .env
cd ai-voice-backend
cp env.example .env

# 3. Chỉnh sửa .env
# USE_REAL_TTS=true

# 4. Khởi động Redis
redis-server

# 5. Khởi động Celery Worker (terminal mới)
celery -A celery_app worker --loglevel=info --concurrency=2

# 6. Khởi động Backend (terminal mới)
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# 7. Khởi động Frontend (terminal mới)
cd ai-voice-studio
npm run dev
```

## 🎮 Sử dụng

### 1. Tạo giọng nói nhanh (văn bản ngắn)

1. Truy cập: http://localhost:3000/vi/studio
2. Nhập văn bản vào textarea
3. Chọn ngôn ngữ và giọng nói
4. Điều chỉnh tốc độ, cao độ, cảm xúc
5. Click "Tạo giọng nói"
6. Nghe và tải về

### 2. Upload file lớn (không giới hạn)

1. Click tab "Upload file lớn"
2. Chọn file (TXT, PDF, DOCX, CSV, XLSX)
3. Click "Bắt đầu xử lý"
4. Theo dõi tiến trình
5. Tải audio và phụ đề khi hoàn tất

### 3. Tính năng khác

- **Nghe thử (Local)**: Sử dụng Web Speech API của trình duyệt
- **Dịch tự động**: Detect ngôn ngữ và dịch sang ngôn ngữ khác
- **Xuất phụ đề**: Tạo file SRT/VTT đồng bộ với audio
- **Lịch sử**: Xem lại các file đã tạo

## 🔧 Troubleshooting

### Lỗi "Failed to fetch"
- Kiểm tra backend đang chạy: http://localhost:8000
- Kiểm tra CORS trong `app/main.py`
- Kiểm tra `NEXT_PUBLIC_BACKEND_URL` trong `.env.local`

### Lỗi "Redis connection failed"
```bash
# Kiểm tra Redis đang chạy
redis-cli ping
# Phải trả về: PONG

# Khởi động Redis
redis-server
```

### Lỗi "CUDA out of memory"
- Giảm `--concurrency` của Celery worker
- Hoặc dùng CPU: `USE_REAL_TTS=false`

### Lỗi "Model not found"
```bash
# Xóa cache và download lại
rm -rf ~/.local/share/tts/
python -c "from TTS.api import TTS; TTS('tts_models/multilingual/multi-dataset/xtts_v2')"
```

### Frontend không build được
```bash
# Xóa node_modules và cài lại
rm -rf node_modules package-lock.json
npm install
```

## 📊 Performance

### Mock TTS (Development):
- ⚡ Tốc độ: ~1 giây cho 1000 ký tự
- 💾 RAM: ~100MB
- 🎯 Chất lượng: Silence (test only)

### Real TTS (Production):
- 🐢 Tốc độ: ~5-10 giây cho 1000 ký tự (CPU), ~1-2 giây (GPU)
- 💾 RAM: ~4GB
- 🎯 Chất lượng: Giọng AI thật, tự nhiên

### File lớn (1GB):
- 📦 Chunks: ~200 chunks (5k ký tự/chunk)
- ⏱️ Thời gian: ~10-20 phút (CPU), ~3-5 phút (GPU)
- 💾 Disk: ~2GB (chunks + final audio)

## 🚀 Production Deployment

### Docker Compose

```yaml
version: '3.8'
services:
  redis:
    image: redis:alpine
    ports:
      - "6379:6379"
  
  celery_worker:
    build: .
    command: celery -A celery_app worker --loglevel=info --concurrency=4
    depends_on:
      - redis
    environment:
      - USE_REAL_TTS=true
      - REDIS_URL=redis://redis:6379/0
    volumes:
      - ./data:/app/data
      - ./static:/app/static
  
  backend:
    build: .
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000
    ports:
      - "8000:8000"
    depends_on:
      - redis
      - celery_worker
    environment:
      - USE_REAL_TTS=true
      - REDIS_URL=redis://redis:6379/0
    volumes:
      - ./data:/app/data
      - ./static:/app/static
  
  frontend:
    build:
      context: ./ai-voice-studio
    ports:
      - "3000:3000"
    environment:
      - NEXT_PUBLIC_BACKEND_URL=http://backend:8000
    depends_on:
      - backend
```

```bash
# Build và chạy
docker-compose up -d

# Xem logs
docker-compose logs -f

# Dừng
docker-compose down
```

## 📚 Tài liệu chi tiết

- [README_CELERY.md](./README_CELERY.md) - Hướng dẫn Celery + Redis
- [README_XTTS.md](./README_XTTS.md) - Hướng dẫn Coqui XTTS
- [API Documentation](./docs/API.md) - API endpoints
- [Architecture](./docs/ARCHITECTURE.md) - Kiến trúc hệ thống

## 🤝 Đóng góp

1. Fork repository
2. Tạo feature branch: `git checkout -b feature/AmazingFeature`
3. Commit changes: `git commit -m 'Add AmazingFeature'`
4. Push to branch: `git push origin feature/AmazingFeature`
5. Mở Pull Request

## 📄 License

MIT License - Xem [LICENSE](./LICENSE) để biết thêm chi tiết.

## 🆘 Hỗ trợ

- 📧 Email: support@aivoicestudio.com
- 💬 Discord: https://discord.gg/aivoicestudio
- 📖 Wiki: https://github.com/aivoicestudio/wiki

---

**Made with ❤️ by AI Voice Studio Team**

