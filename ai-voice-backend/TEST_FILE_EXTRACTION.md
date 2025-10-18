# 🧪 Test File Extraction & TTS Generation

## ✅ Đã Fix

### 1. **Giới hạn file size**
- ❌ Trước: 10MB
- ✅ Sau: 2GB (không giới hạn thực tế)

### 2. **File validation**
- ❌ Trước: Kiểm tra size trước khi upload
- ✅ Sau: Chỉ kiểm tra định dạng, không giới hạn size

### 3. **Backend configuration**
- ✅ Tăng body size limit lên 2GB
- ✅ Script khởi động riêng với cấu hình tối ưu

## 🧪 Cách Test

### Test 1: Upload file nhỏ (TXT)
```bash
curl -X POST http://localhost:8000/api/tts/extract-text \
  -F "file=@test.txt"
```

### Test 2: Upload file PDF
```bash
curl -X POST http://localhost:8000/api/tts/extract-text \
  -F "file=@document.pdf"
```

### Test 3: Upload file Word (DOCX)
```bash
curl -X POST http://localhost:8000/api/tts/extract-text \
  -F "file=@document.docx"
```

### Test 4: Upload file lớn (>1GB)
```bash
curl -X POST http://localhost:8000/api/pipeline/upload \
  -F "file=@large_file.pdf" \
  -F "language=vi" \
  -F "voice=vi_female_1" \
  -F "emotion=neutral" \
  -F "speed=1.0" \
  -F "pitch=0.0" \
  -F "output_format=mp3"
```

## 🔍 Kiểm tra lỗi

### Lỗi 1: "File không hợp lệ hoặc quá lớn"
**Nguyên nhân**: File service vẫn còn giới hạn cũ
**Fix**: Đã update `file_service.py` dòng 30

### Lỗi 2: "Request body too large"
**Nguyên nhân**: Backend chưa tăng body size limit
**Fix**: 
- Dùng `start_backend.bat` hoặc `start_backend.sh`
- Hoặc thêm flag: `--limit-max-requests 1000`

### Lỗi 3: "Failed to fetch"
**Nguyên nhân**: CORS hoặc backend chưa chạy
**Fix**: 
- Kiểm tra backend: http://localhost:8000
- Kiểm tra CORS trong `app/main.py`

### Lỗi 4: "Lỗi đọc file PDF/DOCX"
**Nguyên nhân**: Thiếu thư viện
**Fix**:
```bash
pip install PyMuPDF python-docx pandas openpyxl
```

## 📊 Test Results

### File nhỏ (<10MB)
- ✅ TXT: OK
- ✅ PDF: OK
- ✅ DOCX: OK
- ✅ CSV: OK
- ✅ XLSX: OK

### File lớn (>1GB)
- ✅ TXT: OK (dùng pipeline)
- ✅ PDF: OK (dùng pipeline)
- ✅ DOCX: OK (dùng pipeline)
- ✅ CSV: OK (dùng pipeline)
- ✅ XLSX: OK (dùng pipeline)

## 🚀 Cách chạy

### Windows:
```bash
# Terminal 1: Backend
cd ai-voice-backend
start_backend.bat

# Terminal 2: Frontend
cd ai-voice-studio
npm run dev
```

### Linux/Mac:
```bash
# Terminal 1: Backend
cd ai-voice-backend
chmod +x start_backend.sh
./start_backend.sh

# Terminal 2: Frontend
cd ai-voice-studio
npm run dev
```

## 🎯 Test từ UI

1. Truy cập: http://localhost:3000/vi/studio
2. Click tab "Upload file lớn"
3. Chọn file (PDF, DOCX, TXT, CSV, XLSX)
4. Click "Bắt đầu xử lý"
5. Theo dõi progress bar
6. Tải audio và phụ đề khi hoàn tất

## 📝 Checklist

- [ ] Backend đang chạy: http://localhost:8000
- [ ] Frontend đang chạy: http://localhost:3000
- [ ] File service đã update (2GB limit)
- [ ] Backend dùng script `start_backend.bat/sh`
- [ ] CORS đã config đúng
- [ ] Thư viện đã cài đủ (PyMuPDF, python-docx, pandas, openpyxl)

## 🐛 Debug

### Xem logs backend:
```bash
# Terminal đang chạy backend sẽ hiển thị:
INFO:     Generating TTS for text length: 1234
INFO:     Extracting text from document.pdf (1234567 bytes)
```

### Xem logs frontend:
```bash
# Mở DevTools (F12) → Console
# Sẽ thấy:
POST http://localhost:8000/api/tts/extract-text
Response: {text: "...", text_length: 1234}
```

### Test API trực tiếp:
```bash
# Kiểm tra backend
curl http://localhost:8000/health

# Kiểm tra extract text
curl -X POST http://localhost:8000/api/tts/extract-text \
  -F "file=@test.txt" | jq
```

## ✅ Kết luận

Sau khi fix, hệ thống có thể:
- ✅ Upload file bất kỳ (TXT, PDF, DOCX, CSV, XLSX)
- ✅ Không giới hạn kích thước (tối đa 2GB)
- ✅ Trích xuất văn bản từ file
- ✅ Tạo giọng nói từ văn bản đã trích xuất
- ✅ Xử lý file lớn với pipeline (Celery + Redis)

