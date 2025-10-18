# Hướng dẫn sử dụng Celery + Redis cho AI Voice Studio

## 1. Cài đặt Redis

### Windows:
```bash
# Tải Redis từ: https://github.com/microsoftarchive/redis/releases
# Hoặc dùng Docker:
docker run -d -p 6379:6379 redis:alpine
```

### Linux/Mac:
```bash
# Ubuntu/Debian
sudo apt-get install redis-server

# Mac
brew install redis
brew services start redis
```

## 2. Cài đặt dependencies

```bash
cd ai-voice-backend
pip install -r requirements.txt
```

## 3. Khởi động hệ thống

### Terminal 1: Redis (nếu chưa chạy)
```bash
redis-server
```

### Terminal 2: Celery Worker
```bash
cd ai-voice-backend
celery -A celery_app worker --loglevel=info --concurrency=4 --pool=threads
```

### Terminal 3: FastAPI Backend
```bash
cd ai-voice-backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Terminal 4: Flower (Monitoring UI - Optional)
```bash
cd ai-voice-backend
celery -A celery_app flower --port=5555
```
Sau đó truy cập: http://localhost:5555

### Terminal 5: Frontend
```bash
cd ai-voice-studio
npm run dev
```

## 4. Test Pipeline với file lớn

### Sử dụng curl:
```bash
curl -X POST http://localhost:8000/api/pipeline/upload \
  -F "file=@/path/to/large_file.pdf" \
  -F "language=vi" \
  -F "voice=vi_female_1" \
  -F "emotion=neutral" \
  -F "speed=1.0" \
  -F "pitch=0.0" \
  -F "output_format=mp3"
```

Response:
```json
{
  "job_id": "abc-123-def-456",
  "status": "started"
}
```

### Kiểm tra tiến trình:
```bash
curl http://localhost:8000/api/pipeline/progress/abc-123-def-456
```

Response:
```json
{
  "status": "running",
  "message": "Processing chunks with Celery...",
  "job_id": "abc-123-def-456",
  "total_chunks": 150,
  "processed_chunks": 45,
  "percent": 30,
  "final_audio": null,
  "final_subtitles": null
}
```

### Khi hoàn tất:
```json
{
  "status": "done",
  "message": "Completed",
  "job_id": "abc-123-def-456",
  "total_chunks": 150,
  "processed_chunks": 150,
  "percent": 100,
  "final_audio": "/static/pipeline/abc-123-def-456/final_abc-123-def-456.mp3",
  "final_subtitles": "/static/subtitles/abc-123-def-456.srt"
}
```

## 5. Cấu hình nâng cao

### Tăng số worker:
```bash
celery -A celery_app worker --loglevel=info --concurrency=8 --pool=threads
```

### Sử dụng process pool thay vì threads (nhanh hơn nhưng tốn RAM):
```bash
celery -A celery_app worker --loglevel=info --concurrency=4 --pool=processes
```

### Monitor tasks real-time:
```bash
celery -A celery_app inspect active
celery -A celery_app inspect scheduled
celery -A celery_app inspect reserved
```

## 6. Troubleshooting

### Redis không kết nối được:
```bash
# Kiểm tra Redis đang chạy
redis-cli ping
# Phải trả về: PONG
```

### Celery worker không nhận task:
- Kiểm tra Celery worker đang chạy
- Kiểm tra Redis đang chạy
- Kiểm tra logs của worker để xem lỗi

### Task bị timeout:
- Tăng `task_time_limit` trong `celery_app.py`
- Hoặc tăng timeout khi gọi `task.get(timeout=...)` trong code

### Memory leak:
- Worker sẽ tự restart sau 10 tasks (đã cấu hình `worker_max_tasks_per_child=10`)
- Nếu vẫn leak, giảm `worker_max_tasks_per_child` xuống 5

## 7. Tối ưu hiệu năng

### Với GPU (NVIDIA):
```bash
# Cài CUDA toolkit
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Chạy worker với GPU
CUDA_VISIBLE_DEVICES=0 celery -A celery_app worker --loglevel=info --concurrency=2
```

### Với nhiều CPU cores:
```bash
# Số concurrency = số cores
celery -A celery_app worker --loglevel=info --concurrency=16 --pool=threads
```

## 8. Production Deployment

### Sử dụng Supervisor (Linux):
```ini
[program:celery_worker]
command=/path/to/venv/bin/celery -A celery_app worker --loglevel=info --concurrency=4
directory=/path/to/ai-voice-backend
user=www-data
autostart=true
autorestart=true
stdout_logfile=/var/log/celery_worker.log
stderr_logfile=/var/log/celery_worker_error.log
```

### Sử dụng Docker Compose:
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
    volumes:
      - ./data:/app/data
      - ./static:/app/static
```

## 9. Resume Jobs (Chống mất dữ liệu)

Hệ thống tự động lưu checkpoint cho mỗi chunk. Nếu worker crash:
1. Chunk đã xử lý: vẫn còn trong `data/pipeline/{job_id}/`
2. Chunk chưa xử lý: Celery sẽ retry tự động (đã cấu hình `autoretry_for`)
3. Metadata: lưu trong memory (có thể nâng cấp lên Redis/PostgreSQL)

## 10. Kết luận

Với Celery + Redis, hệ thống có thể:
- ✅ Xử lý file cực lớn (>1GB) không giới hạn
- ✅ Render song song nhiều chunks cùng lúc
- ✅ Tự động retry khi lỗi
- ✅ Resume khi crash
- ✅ Monitor real-time qua Flower
- ✅ Scale horizontal (thêm worker)

