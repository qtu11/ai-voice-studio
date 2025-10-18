# 🌐 AI Voice Studio - Cloud Deployment Guide

## 🚀 Deploy Website Lên Internet (Miễn Phí)

### 📋 Tổng Quan
- **Frontend**: Vercel (miễn phí, tự động deploy)
- **Backend**: Railway (miễn phí, dễ setup)
- **Kết quả**: Website có thể truy cập từ bất kỳ đâu trên thế giới!

---

## 🎯 Bước 1: Chuẩn Bị GitHub Repository

### Tạo Repository trên GitHub:
1. Vào https://github.com/new
2. Tên repository: `ai-voice-studio`
3. Chọn **Public** (cần thiết cho free deployment)
4. **KHÔNG** tích "Initialize with README"
5. Click "Create repository"

### Upload Code lên GitHub:
```bash
# Trong thư mục project
git init
git add .
git commit -m "Initial commit for cloud deployment"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/ai-voice-studio.git
git push -u origin main
```

---

## 🚂 Bước 2: Deploy Backend lên Railway

### Setup Railway:
1. Vào https://railway.app
2. Sign up với GitHub
3. Click "New Project"
4. Chọn "Deploy from GitHub repo"
5. Chọn repository `ai-voice-studio`
6. Chọn folder `ai-voice-backend`

### Environment Variables:
Trong Railway dashboard, thêm:
```
USE_REAL_TTS=true
USE_REAL_STT=true
WHISPER_MODEL=base
PYTHONUTF8=1
```

### Kết quả:
- Railway sẽ tự động detect Python
- Deploy và cho URL: `https://your-app.railway.app`
- **Lưu URL này!**

---

## ▲ Bước 3: Deploy Frontend lên Vercel

### Setup Vercel:
1. Vào https://vercel.com
2. Sign up với GitHub
3. Click "New Project"
4. Import repository `ai-voice-studio`
5. Set **Root Directory** = `ai-voice-studio`

### Environment Variables:
Trong Vercel dashboard, thêm:
```
NEXT_PUBLIC_BACKEND_URL=https://your-app.railway.app
NODE_ENV=production
```

### Deploy:
- Click "Deploy"
- Vercel sẽ build và deploy tự động
- **Lưu URL này!**

---

## 🎉 Bước 4: Test Website

### URLs để test:
- **Frontend**: `https://your-app.vercel.app`
- **Backend**: `https://your-app.railway.app`
- **Studio**: `https://your-app.vercel.app/vi/studio`
- **API Docs**: `https://your-app.railway.app/docs`

### Test các chức năng:
1. ✅ Mở website từ điện thoại/tablet
2. ✅ Chọn giọng nói khác nhau
3. ✅ Tạo audio và download
4. ✅ Test translation
5. ✅ Test trên các thiết bị khác

---

## 🔄 Auto Updates

### Khi có thay đổi code:
```bash
git add .
git commit -m "Update feature"
git push origin main
```

**Cả Vercel và Railway sẽ tự động redeploy!**

---

## 💰 Chi Phí

### Miễn Phí Hoàn Toàn:
- **Vercel**: 100GB bandwidth/tháng
- **Railway**: 500 giờ runtime/tháng
- **GitHub**: Unlimited public repositories

### Nâng Cấp (Tùy chọn):
- **Vercel Pro**: $20/tháng (nhiều bandwidth hơn)
- **Railway Pro**: $5/tháng (nhiều resources hơn)

---

## 🎯 Kết Quả Cuối Cùng

Sau khi deploy thành công:

### 🌍 Global Access:
- Bất kỳ ai trên thế giới đều có thể truy cập
- Hoạt động trên mọi thiết bị (desktop, mobile, tablet)
- HTTPS bảo mật
- Tốc độ nhanh nhờ CDN

### 📱 Share Website:
- Gửi link cho bạn bè, khách hàng
- Đăng lên social media
- Embed vào website khác
- Sử dụng làm portfolio

### 🎤 Features Hoàn Chỉnh:
- 107 giọng nói với đặc trưng riêng
- Translation 11 ngôn ngữ
- TTS generation đa format
- Modern UI với 3D effects
- Mobile responsive

---

## 🆘 Troubleshooting

### Backend không hoạt động:
- Kiểm tra Railway logs
- Verify environment variables
- Check Python version compatibility

### Frontend không kết nối được backend:
- Verify `NEXT_PUBLIC_BACKEND_URL` trong Vercel
- Check CORS settings
- Test backend URL trực tiếp

### Audio không generate:
- Check Railway backend status
- Verify TTS service configuration
- Check file permissions

---

## 🎊 Chúc Mừng!

Website của anh Tú giờ đã live trên internet!
Bất kỳ ai cũng có thể truy cập và sử dụng AI Voice Studio từ bất kỳ đâu trên thế giới! 🌍
