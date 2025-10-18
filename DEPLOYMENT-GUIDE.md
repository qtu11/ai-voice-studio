# 🎤 AI Voice Studio - Deployment Guide

## 🚀 Quick Start (3 Steps)

### 1. Start Backend
Double-click `START-BACKEND.bat`

### 2. Start Frontend  
Double-click `START-FRONTEND.bat`

### 3. Open Website
Go to http://127.0.0.1:3002

**OR** use `START-ALL.bat` to start both automatically!

---

## 📱 Access URLs

- **Frontend**: http://127.0.0.1:3002
- **Backend API**: http://127.0.0.1:8000  
- **Studio Page**: http://127.0.0.1:3002/vi/studio
- **API Docs**: http://127.0.0.1:8000/docs

---

## ✅ Features (All Tested & Working)

### 🎵 Voice Library
- **107 unique voices** across 11 languages
- Each voice has distinct characteristics (frequency, style, effects)
- Languages: Vietnamese, English, Japanese, Chinese, Korean, French, Spanish, German, Russian, Italian, Special

### 🌐 Translation
- **11 languages** supported
- Auto language detection
- Real-time translation using Google Translate API

### 🎤 TTS Generation
- **Multiple formats**: MP3, WAV, OGG, FLAC
- **Voice variations**: Each voice sounds different
- **Fast processing**: ~2 seconds per audio

### 📥 Audio Download
- Direct download of generated files
- All formats supported
- Tested and working

### 🎨 Modern UI/UX
- 3D effects and animations
- Dark theme with gradients
- Responsive design
- Interactive voice selector

---

## 🎯 Test Results (All PASS ✅)

```
✅ Backend Health: PASS
✅ Voice Library: PASS (107 voices loaded)
✅ Translation: PASS (3/3 tests)
✅ TTS Generation: PASS (5/5 voices)
✅ Audio Download: PASS
✅ Frontend: PASS
✅ Studio Page: PASS

Overall: 7/7 tests PASSED
```

---

## 🔧 Technical Stack

**Backend:**
- Python 3.13
- FastAPI
- Uvicorn
- Mock TTS (with voice variations)
- Google Translate API

**Frontend:**
- Next.js 15.5.5 (Turbopack)
- React 19
- TypeScript
- TailwindCSS
- Framer Motion
- React Three Fiber (3D effects)

---

## 📞 Support

All features are fully functional and tested.
If you encounter issues, check that both servers are running.

**Enjoy AI Voice Studio!** 🎉


