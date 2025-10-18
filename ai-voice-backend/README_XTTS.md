# Hướng dẫn cài đặt và sử dụng Coqui XTTS (Real TTS)

## 1. Yêu cầu hệ thống

### Tối thiểu:
- Python 3.10+
- RAM: 8GB
- Disk: 10GB free space
- CPU: 4 cores

### Khuyến nghị:
- RAM: 16GB+
- GPU: NVIDIA RTX 3060 trở lên (8GB VRAM)
- Disk: 20GB+ free space
- CPU: 8+ cores

## 2. Cài đặt Coqui TTS

### Bước 1: Cài đặt PyTorch (với CUDA nếu có GPU)

#### CPU only:
```bash
pip install torch torchvision torchaudio
```

#### GPU (NVIDIA):
```bash
# CUDA 11.8
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# CUDA 12.1
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

### Bước 2: Cài đặt Coqui TTS
```bash
pip install TTS
```

### Bước 3: Cài đặt các dependencies khác
```bash
cd ai-voice-backend
pip install -r requirements.txt
```

## 3. Cấu hình

### Tạo file `.env`:
```bash
cp env.example .env
```

### Chỉnh sửa `.env`:
```env
USE_REAL_TTS=true
REDIS_URL=redis://localhost:6379/0
```

## 4. Download Models

Coqui TTS sẽ tự động download models khi chạy lần đầu. Model sẽ được lưu tại:
- Linux/Mac: `~/.local/share/tts/`
- Windows: `C:\Users\<username>\AppData\Local\tts\`

### Models được sử dụng:
- **XTTS v2**: `tts_models/multilingual/multi-dataset/xtts_v2`
  - Hỗ trợ 17+ ngôn ngữ
  - Voice cloning
  - Chất lượng cao
  - Size: ~1.7GB

### Download thủ công (optional):
```python
from TTS.api import TTS
tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2")
```

## 5. Voice Samples (Voice Cloning)

### Chuẩn bị voice samples:
1. Tạo thư mục `data/voice_samples/`
2. Thêm file WAV cho mỗi giọng:
   - `vi_female_1.wav` - Giọng nữ Việt Nam (3-10 giây)
   - `vi_male_1.wav` - Giọng nam Việt Nam (3-10 giây)
   - `en_female_1.wav` - Female English voice
   - `en_male_1.wav` - Male English voice
   - ...

### Yêu cầu voice sample:
- Format: WAV, 22050Hz, mono
- Duration: 3-10 giây
- Chất lượng: Không nhiễu, rõ ràng
- Nội dung: Câu đầy đủ, tự nhiên

### Convert audio sang WAV:
```bash
# Sử dụng ffmpeg
ffmpeg -i input.mp3 -ar 22050 -ac 1 output.wav
```

## 6. Khởi động hệ thống

### Terminal 1: Redis
```bash
redis-server
```

### Terminal 2: Celery Worker
```bash
cd ai-voice-backend
celery -A celery_app worker --loglevel=info --concurrency=2
```

### Terminal 3: FastAPI Backend
```bash
cd ai-voice-backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Terminal 4: Frontend
```bash
cd ai-voice-studio
npm run dev
```

## 7. Test Real TTS

### Sử dụng curl:
```bash
curl -X POST http://localhost:8000/api/tts/render \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Xin chào! Đây là giọng đọc AI tiếng Việt.",
    "language": "vi",
    "voice": "vi_female_1",
    "emotion": "happy",
    "speed": 1.1,
    "pitch": 0.02,
    "style": "studio",
    "output_format": "mp3"
  }'
```

### Response:
```json
{
  "url": "/static/output/abc-123.mp3",
  "duration": 3.5,
  "metadata": {
    "voice_used": "Linh",
    "language": "vi",
    "emotion": "happy",
    "speed": 1.1,
    "pitch": 0.02,
    "style": "studio",
    "format": "mp3",
    "size_kb": 56.2,
    "text_length": 40,
    "processing_time": 2.3,
    "device": "cuda",
    "mock_mode": false
  }
}
```

## 8. Performance Optimization

### Với GPU:
```bash
# Kiểm tra GPU
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"

# Nếu có nhiều GPU, chọn GPU cụ thể
export CUDA_VISIBLE_DEVICES=0
```

### Tối ưu RAM:
```python
# Trong tts_service_real.py
# Giảm batch size nếu RAM không đủ
self.model.tts_to_file(
    text=text,
    language=xtts_lang,
    file_path=str(output_file),
    speaker_wav=speaker_wav,
    # Thêm param này nếu cần
    # temperature=0.7,
    # length_penalty=1.0,
)
```

### Cache models:
Models sẽ được cache sau lần đầu tiên, lần sau sẽ load nhanh hơn.

## 9. Troubleshooting

### Lỗi "CUDA out of memory":
```bash
# Giảm concurrency của Celery worker
celery -A celery_app worker --loglevel=info --concurrency=1

# Hoặc dùng CPU thay GPU
export USE_REAL_TTS=false
```

### Lỗi "Model not found":
```bash
# Xóa cache và download lại
rm -rf ~/.local/share/tts/
python -c "from TTS.api import TTS; TTS('tts_models/multilingual/multi-dataset/xtts_v2')"
```

### Lỗi "No module named 'TTS'":
```bash
pip install TTS --upgrade
```

### Chất lượng giọng không tốt:
1. Kiểm tra voice sample (đủ dài, rõ ràng, không nhiễu)
2. Thử điều chỉnh `temperature` và `length_penalty`
3. Thử giọng khác hoặc tạo voice sample mới

### Tốc độ chậm:
1. Sử dụng GPU thay vì CPU
2. Giảm độ dài text (chia nhỏ hơn)
3. Tăng số Celery workers
4. Sử dụng SSD thay vì HDD

## 10. So sánh Mock vs Real TTS

| Tính năng | Mock TTS | Real TTS (XTTS) |
|-----------|----------|-----------------|
| Chất lượng | ❌ Silence | ✅ Giọng AI thật |
| Tốc độ | ⚡ Nhanh | 🐢 Chậm hơn |
| RAM | 💚 ~100MB | 💛 ~4GB |
| GPU | ❌ Không cần | ✅ Cần (khuyến nghị) |
| Voice cloning | ❌ Không | ✅ Có |
| Đa ngôn ngữ | ✅ UI only | ✅ Thật sự |
| Offline | ✅ 100% | ✅ 100% |

## 11. Production Deployment

### Dockerfile với GPU:
```dockerfile
FROM nvidia/cuda:11.8.0-runtime-ubuntu22.04

WORKDIR /app

RUN apt-get update && apt-get install -y \
    python3.10 python3-pip ffmpeg

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV USE_REAL_TTS=true
ENV CUDA_VISIBLE_DEVICES=0

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Docker Compose với GPU:
```yaml
version: '3.8'
services:
  backend:
    build: .
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
    environment:
      - USE_REAL_TTS=true
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - redis
      - celery_worker
```

## 12. Kết luận

Với Coqui XTTS, hệ thống có thể:
- ✅ Tạo giọng AI thật sự (không phải silence)
- ✅ Hỗ trợ 17+ ngôn ngữ
- ✅ Voice cloning (clone giọng người thật)
- ✅ Chất lượng cao, tự nhiên
- ✅ 100% offline, không cần API ngoài
- ✅ Tuỳ chỉnh tốc độ, cao độ, cảm xúc

**Lưu ý**: Real TTS cần nhiều tài nguyên hơn Mock TTS. Khuyến nghị dùng GPU để có tốc độ tốt nhất.

