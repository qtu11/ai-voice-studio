# 🌐 AI Voice Studio - Cloud Deployment Guide

## 🚀 Deployment Plan

### Frontend → Vercel (Free)
- Automatic deployments from GitHub
- Global CDN
- Custom domain support
- SSL certificate included

### Backend → Railway (Free)
- Easy Python deployment
- Automatic scaling
- Environment variables support
- Database support

---

## 📋 Step-by-Step Deployment

### 1. Prepare for Deployment

#### Frontend (Vercel)
- ✅ Next.js app ready
- ✅ Environment variables configured
- ✅ Build script working

#### Backend (Railway)
- ✅ FastAPI app ready
- ✅ Requirements.txt prepared
- ✅ CORS configured for production

### 2. Deploy Backend to Railway

1. Go to https://railway.app
2. Sign up with GitHub
3. Create new project
4. Connect GitHub repository
5. Deploy from `ai-voice-backend` folder
6. Set environment variables
7. Get production URL

### 3. Deploy Frontend to Vercel

1. Go to https://vercel.com
2. Sign up with GitHub
3. Import project
4. Connect to `ai-voice-studio` folder
5. Set environment variables
6. Deploy automatically

### 4. Configure Production URLs

Update frontend to use Railway backend URL instead of localhost.

---

## 🔧 Required Environment Variables

### Backend (Railway)
```
USE_REAL_TTS=true
USE_REAL_STT=true
WHISPER_MODEL=base
PYTHONUTF8=1
```

### Frontend (Vercel)
```
NEXT_PUBLIC_BACKEND_URL=https://your-railway-app.railway.app
NODE_ENV=production
```

---

## 📱 Final URLs

After deployment:
- **Frontend**: https://your-app.vercel.app
- **Backend**: https://your-app.railway.app
- **Studio**: https://your-app.vercel.app/vi/studio

---

## ✅ Benefits

- 🌍 **Global Access**: Anyone can access from anywhere
- 📱 **Mobile Friendly**: Works on all devices
- 🔒 **HTTPS**: Secure connections
- ⚡ **Fast**: Global CDN
- 🔄 **Auto Deploy**: Updates automatically from GitHub
- 💰 **Free**: No cost for basic usage
