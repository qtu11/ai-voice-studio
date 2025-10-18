# 🎙️ AI Voice Studio - Backend

> Text-to-Speech Offline đa ngôn ngữ với Coqui XTTS

## 📋 Tổng quan

AI Voice Studio là nền tảng TTS offline hoàn chỉnh với:
- ✅ Xử lý file lớn không giới hạn (>1GB)
- ✅ Hỗ trợ 17+ ngôn ngữ
- ✅ Voice cloning với Coqui XTTS
- ✅ Xử lý song song với Celery + Redis
- ✅ 100% offline

## 🚀 Quick Start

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

## 📚 Tài liệu

| File | Mô tả |
|------|-------|
| [QUICK_START.md](./QUICK_START.md) | Khởi động nhanh (1 lệnh) |
| [SOLUTION_SUMMARY.md](./SOLUTION_SUMMARY.md) | Tổng hợp giải pháp |
| [README_SETUP.md](./README_SETUP.md) | Hướng dẫn setup chi tiết |
| [README_CELERY.md](./README_CELERY.md) | Celery + Redis |
| [README_XTTS.md](./README_XTTS.md) | Coqui XTTS |
| [TEST_FILE_EXTRACTION.md](./TEST_FILE_EXTRACTION.md) | Test guide |

## 🏗️ Kiến trúc

```
ai-voice-backend/
├── app/
│   ├── main.py                 # FastAPI app
│   ├── routers/
│   │   ├── tts.py             # TTS endpoints
│   │   └── pipeline.py        # Pipeline endpoints
│   ├── services/
│   │   ├── tts_service.py     # TTS service (Mock/Real)
│   │   ├── tts_service_real.py # Coqui XTTS
│   │   ├── file_service.py    # File extraction
│   │   ├── translation_service.py # Translation
│   │   ├── history_service.py # History management
│   │   ├── subtitle_service.py # Subtitle generation
│   │   └── pipeline_service.py # Large file processing
│   ├── tasks/
│   │   └── tts_tasks.py       # Celery tasks
│   └── schemas/
│       └── tts.py             # Pydantic models
├── celery_app.py              # Celery configuration
├── requirements.txt           # Python dependencies
├── start_all.bat/sh           # Startup script
├── start_backend.bat/sh       # Backend only
├── start_workers.bat/sh       # Celery workers
└── test_file_extraction.py    # Test script
```

## 🔧 API Endpoints

### TTS
- `POST /api/tts/render` - Tạo giọng nói
- `GET /api/tts/voices` - Danh sách giọng
- `GET /api/tts/languages` - Danh sách ngôn ngữ

### File Extraction
- `POST /api/tts/extract-text` - Trích xuất văn bản
- `GET /api/tts/supported-formats` - Định dạng hỗ trợ

### Translation
- `POST /api/tts/translate` - Dịch văn bản
- `POST /api/tts/detect-language` - Nhận diện ngôn ngữ

### History
- `GET /api/tts/history` - Lịch sử TTS
- `GET /api/tts/history/{id}` - Chi tiết record
- `DELETE /api/tts/history/{id}` - Xóa record

### Subtitles
- `POST /api/tts/generate-subtitles` - Tạo phụ đề
- `GET /api/tts/subtitle-formats` - Định dạng phụ đề

### Pipeline (Large Files)
- `POST /api/pipeline/upload` - Upload file lớn
- `GET /api/pipeline/progress/{job_id}` - Tiến trình
- `POST /api/pipeline/cancel/{job_id}` - Hủy job

## 🎯 Tính năng

### 1. File Upload không giới hạn
- TXT, PDF, DOCX, CSV, XLSX
- Tối đa 2GB
- Stream processing
- Chunking thông minh

### 2. Pipeline xử lý file lớn
- Upload → Extract → Chunk → TTS → Merge → Output
- Progress tracking
- Cancel anytime
- Resume on crash

### 3. Celery + Redis
- Multi-worker processing
- Auto-retry
- Task queue
- Monitoring với Flower

### 4. Coqui XTTS thật
- Giọng AI tự nhiên
- Voice cloning
- Emotion control
- Speed/pitch adjustment
- 100% offline

## 🛠️ Cài đặt

### Development (Mock TTS):
```bash
cd ai-voice-backend
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Production (Real TTS + Celery):
```bash
# 1. Cài đặt dependencies
pip install -r requirements.txt

# 2. Cài đặt Coqui TTS
pip install TTS

# 3. Tạo file .env
echo "USE_REAL_TTS=true" > .env
echo "REDIS_URL=redis://localhost:6379/0" >> .env

# 4. Khởi động Redis
redis-server

# 5. Khởi động Celery Worker
celery -A celery_app worker --loglevel=info --concurrency=2

# 6. Khởi động Backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## 🧪 Test

### Test 1: Health check
```bash
curl http://localhost:8000/health
```

### Test 2: TTS generation
```bash
curl -X POST http://localhost:8000/api/tts/render \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Xin chào! Đây là thử nghiệm.",
    "language": "vi",
    "voice": "vi_female_1",
    "emotion": "happy",
    "speed": 1.0,
    "pitch": 0.0,
    "style": "studio",
    "output_format": "mp3"
  }'
```

### Test 3: File extraction
```bash
curl -X POST http://localhost:8000/api/tts/extract-text \
  -F "file=@document.pdf"
```

### Test 4: Python script
```bash
python test_file_extraction.py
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

## 🆘 Troubleshooting

### Lỗi "Failed to fetch"
**Fix**: 
1. Kiểm tra backend: http://localhost:8000
2. Kiểm tra CORS trong `app/main.py`
3. Đợi 5-10 giây để backend khởi động xong

### Lỗi "Redis connection failed"
**Fix**: 
```bash
redis-cli ping  # Phải trả về PONG
redis-server    # Khởi động Redis
```

### Lỗi "CUDA out of memory"
**Fix**: 
- Giảm `--concurrency` của Celery worker
- Hoặc dùng CPU: `USE_REAL_TTS=false`

### Lỗi "Model not found"
**Fix**: 
```bash
pip install TTS
python -c "from TTS.api import TTS; TTS('tts_models/multilingual/multi-dataset/xtts_v2')"
```

## 🎯 Roadmap

- [ ] WebSocket streaming
- [ ] Batch processing
- [ ] Voice mixing
- [ ] STT (Speech-to-Text)
- [ ] Dashboard analytics
- [ ] PWA support
- [ ] Docker deployment

## 📄 License

MIT License - Xem [LICENSE](./LICENSE) để biết thêm chi tiết.

## 🤝 Đóng góp

1. Fork repository
2. Tạo feature branch: `git checkout -b feature/AmazingFeature`
3. Commit changes: `git commit -m 'Add AmazingFeature'`
4. Push to branch: `git push origin feature/AmazingFeature`
5. Mở Pull Request

## 🆘 Hỗ trợ

- 📧 Email: support@aivoicestudio.com
- 💬 Discord: https://discord.gg/aivoicestudio
- 📖 Wiki: https://github.com/aivoicestudio/wiki

---

**Made with ❤️ by AI Voice Studio Team**
