#!/usr/bin/env python3
"""
Simple Deploy Script cho AI Voice Studio
Tạo deployment package mà không cần install dependencies
"""
import os
import shutil
from pathlib import Path

def create_deployment_package():
    """Create deployment package"""
    print("📦 Creating deployment package...")
    
    deploy_dir = Path("AI-Voice-Studio-Deployment")
    if deploy_dir.exists():
        shutil.rmtree(deploy_dir)
    
    deploy_dir.mkdir()
    
    # Copy backend
    backend_deploy = deploy_dir / "ai-voice-backend"
    shutil.copytree("ai-voice-backend", backend_deploy)
    
    # Copy frontend
    frontend_deploy = deploy_dir / "ai-voice-studio"
    shutil.copytree("ai-voice-studio", frontend_deploy)
    
    # Remove node_modules to reduce size
    node_modules = frontend_deploy / "node_modules"
    if node_modules.exists():
        shutil.rmtree(node_modules)
    
    # Remove .next to reduce size
    next_dir = frontend_deploy / ".next"
    if next_dir.exists():
        shutil.rmtree(next_dir)
    
    print("✅ Deployment package created")
    return True

def create_startup_scripts():
    """Create startup scripts"""
    print("📝 Creating startup scripts...")
    
    deploy_dir = Path("AI-Voice-Studio-Deployment")
    
    # Backend startup script
    backend_script = deploy_dir / "1-Start-Backend.bat"
    with open(backend_script, 'w', encoding='utf-8') as f:
        f.write("""@echo off
title AI Voice Studio - Backend
echo.
echo ========================================
echo    AI VOICE STUDIO - BACKEND
echo ========================================
echo.
echo Starting Backend Server...
echo.
cd ai-voice-backend
echo Installing Python dependencies...
pip install -r requirements.txt
echo.
echo Starting Backend on http://127.0.0.1:8000
echo Press Ctrl+C to stop
echo.
py -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
pause
""")
    
    # Frontend startup script
    frontend_script = deploy_dir / "2-Start-Frontend.bat"
    with open(frontend_script, 'w', encoding='utf-8') as f:
        f.write("""@echo off
title AI Voice Studio - Frontend
echo.
echo ========================================
echo    AI VOICE STUDIO - FRONTEND
echo ========================================
echo.
echo Starting Frontend Server...
echo.
cd ai-voice-studio
echo Installing Node.js dependencies...
npm install --no-audit --no-fund --legacy-peer-deps
echo.
echo Starting Frontend on http://127.0.0.1:3002
echo Press Ctrl+C to stop
echo.
npm run dev -- --port 3002 --hostname 127.0.0.1
pause
""")
    
    # Combined startup script
    combined_script = deploy_dir / "0-Start-All.bat"
    with open(combined_script, 'w', encoding='utf-8') as f:
        f.write("""@echo off
title AI Voice Studio - Complete
echo.
echo ========================================
echo    AI VOICE STUDIO - COMPLETE SETUP
echo ========================================
echo.
echo This will start both Backend and Frontend
echo.
echo Step 1: Starting Backend...
start "AI Voice Studio - Backend" cmd /k "cd ai-voice-backend && pip install -r requirements.txt && py -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"
echo.
echo Waiting 10 seconds for backend to start...
timeout /t 10 /nobreak >nul
echo.
echo Step 2: Starting Frontend...
start "AI Voice Studio - Frontend" cmd /k "cd ai-voice-studio && npm install --no-audit --no-fund --legacy-peer-deps && npm run dev -- --port 3002 --hostname 127.0.0.1"
echo.
echo ========================================
echo    AI VOICE STUDIO IS STARTING...
echo ========================================
echo.
echo Backend:  http://127.0.0.1:8000
echo Frontend: http://127.0.0.1:3002
echo Studio:   http://127.0.0.1:3002/vi/studio
echo.
echo Both windows will open automatically.
echo Close this window when done.
echo.
pause
""")
    
    # Quick test script
    test_script = deploy_dir / "3-Test-Website.bat"
    with open(test_script, 'w', encoding='utf-8') as f:
        f.write("""@echo off
title AI Voice Studio - Test
echo.
echo ========================================
echo    AI VOICE STUDIO - QUICK TEST
echo ========================================
echo.
echo Testing website functionality...
echo.
echo Opening Frontend...
start http://127.0.0.1:3002
echo.
echo Opening Studio Page...
start http://127.0.0.1:3002/vi/studio
echo.
echo Opening Backend API...
start http://127.0.0.1:8000/docs
echo.
echo All pages should open in your browser.
echo If pages don't load, make sure both servers are running.
echo.
pause
""")
    
    print("✅ Startup scripts created")
    return True

def create_documentation():
    """Create documentation"""
    print("📚 Creating documentation...")
    
    deploy_dir = Path("AI-Voice-Studio-Deployment")
    
    # Main README
    readme = deploy_dir / "README.md"
    with open(readme, 'w', encoding='utf-8') as f:
        f.write("""# 🎤 AI Voice Studio - Complete Package

## 🚀 Quick Start

### Option 1: Start Everything (Recommended)
1. Double-click `0-Start-All.bat`
2. Wait for both servers to start
3. Open http://127.0.0.1:3002

### Option 2: Start Separately
1. Double-click `1-Start-Backend.bat` (wait for it to start)
2. Double-click `2-Start-Frontend.bat`
3. Open http://127.0.0.1:3002

### Option 3: Test Website
1. Make sure both servers are running
2. Double-click `3-Test-Website.bat`

## 📱 Access URLs

- **Frontend**: http://127.0.0.1:3002
- **Backend API**: http://127.0.0.1:8000
- **Studio**: http://127.0.0.1:3002/vi/studio
- **API Docs**: http://127.0.0.1:8000/docs

## 🎯 Features

### ✅ Voice Library (107 Voices)
- **Vietnamese**: 10 voices (Linh, Mai, Nam, Hương, Huy, Trang, Quang, Linh Hoa, Dương, Thanh)
- **English**: 10 voices (John US, Emma UK, Mike AU, Alice UK, Sophia US, William US, Chloe UK, Henry US, Olivia UK, Ethan US)
- **Japanese**: 10 voices (Hana, Yuki, Haru, Akira, Sakura, Riko, Ken, Natsuki, Takumi, Mei)
- **Chinese**: 10 voices (Li Wei, Mei Li, Xiao Yun, Jun, Xiao Hei, Ling, Fang, Chen, Yue, Bo)
- **Korean**: 10 voices (Jisoo, Minho, HaNeul, Jiho, Sujin, Taeyang, Yuna, Seojun, Hyejin, Won)
- **French**: 10 voices (Pierre, Amélie, Luc, Camille, Chantal, François, Sophie, Étienne, Juliette, Marcel)
- **Spanish**: 10 voices (Carlos, Maria, Sofia ES, Juan, Lucia, Diego, Elena, Mateo, Isabella, Rafael)
- **German**: 10 voices (Hans, Greta, Klaus, Anneliese, Lukas, Birgit, Karl, Heidi, Stefan, Ingrid)
- **Russian**: 10 voices (Dmitry, Olga, Svetlana, Ivan, Anastasia, Fyodor, Natalia, Alexei, Katya, Sergei)
- **Italian**: 10 voices (Alessandro, Isabella IT, Sofia IT, Luca IT, Chiara, Giuseppe, Giulia, Marco, Laura IT, Matteo IT)
- **Special**: 17 voices (RobotX, AnimeGirl, AnimeBoy, ChildSoft, ChildStrong, Elder, Whisper, DeepBass, HighPitch, Monster, Announcer, Narrator, Storyteller, Coach, NewsAnchor, Villain, Fairy)

### ✅ Multi-language Translation
- **11 Languages**: Vietnamese, English, Japanese, Chinese, Korean, French, Spanish, German, Russian, Italian, Special
- **Real-time Translation**: Google Translate API integration
- **Language Detection**: Automatic source language detection

### ✅ TTS Generation
- **Multiple Formats**: MP3, WAV, OGG, FLAC
- **Voice Characteristics**: Each voice has unique frequency, style, and effects
- **Audio Download**: Direct download of generated audio files
- **Processing Time**: ~2 seconds per audio file

### ✅ Modern UI/UX
- **3D Effects**: Galaxy background, 3D icons, animations
- **Responsive Design**: Works on desktop, tablet, mobile
- **Dark Theme**: Modern gradient backgrounds
- **Interactive Elements**: Voice selector, translation panel, audio player

## 🎵 Voice Examples

### Vietnamese Voices
- **Linh** (vi_linh_female_1): Gentle, emotional - Northern accent
- **Mai** (vi_mai_female_2): Warm, friendly - Southern accent  
- **Nam** (vi_nam_male_1): Clear, strong - Central accent
- **Hương** (vi_huong_female_3): Innocent, cute - Child voice
- **Huy** (vi_huy_male_2): Energetic, lively - Child voice

### English Voices
- **Sophia US** (en_sophia_us_female_3): Bright, youthful - American accent
- **Emma UK** (en_emma_uk_female_1): Elegant, classic - British accent
- **John US** (en_john_us_male_1): Neutral, clear - American accent

### Japanese Voices
- **Hana** (ja_hana_female_1): Gentle, graceful - Tokyo accent
- **Yuki** (ja_yuki_female_2): Anime, bright - Cheerful style
- **Haru** (ja_haru_male_1): Anime, energetic - Dynamic style

## 🔧 Technical Requirements

- **Python**: 3.8+ (for backend)
- **Node.js**: 18+ (for frontend)
- **npm**: Latest version
- **Memory**: 4GB+ RAM recommended
- **Storage**: 2GB+ free space

## 📞 Support

If you encounter any issues:

1. **Backend not starting**: Check Python installation and dependencies
2. **Frontend not starting**: Check Node.js installation and npm
3. **Audio not generating**: Check backend is running on port 8000
4. **Translation not working**: Check internet connection

## 🎉 Enjoy AI Voice Studio!

This package contains everything you need to run AI Voice Studio locally.
All features are fully functional and ready to use!
""")
    
    # Quick start guide
    quickstart = deploy_dir / "QUICK-START.md"
    with open(quickstart, 'w', encoding='utf-8') as f:
        f.write("""# 🚀 Quick Start Guide

## 1. Start the Application
Double-click `0-Start-All.bat` and wait for both servers to start.

## 2. Open the Website
Go to http://127.0.0.1:3002

## 3. Use the Studio
1. Go to http://127.0.0.1:3002/vi/studio
2. Select a voice from the dropdown
3. Enter text to convert
4. Click "Generate Speech"
5. Download the audio file

## 4. Test Translation
1. Use the translation panel
2. Enter text in any language
3. Select target language
4. Click "Translate"

## 5. Explore Voice Library
- Browse 107 different voices
- Each voice has unique characteristics
- Test different languages and styles

That's it! Enjoy AI Voice Studio! 🎉
""")
    
    print("✅ Documentation created")
    return True

def main():
    """Main deployment function"""
    print("🚀 AI VOICE STUDIO - SIMPLE DEPLOYMENT")
    print("=" * 50)
    
    steps = [
        ("Create Deployment Package", create_deployment_package),
        ("Create Startup Scripts", create_startup_scripts),
        ("Create Documentation", create_documentation),
    ]
    
    for step_name, step_func in steps:
        print(f"\n📋 {step_name}...")
        try:
            success = step_func()
            if not success:
                print(f"❌ {step_name} failed!")
                return False
        except Exception as e:
            print(f"❌ {step_name} failed: {e}")
            return False
    
    print("\n" + "=" * 50)
    print("🎉 DEPLOYMENT COMPLETED SUCCESSFULLY!")
    print("=" * 50)
    print("\n📁 Deployment package created: ./AI-Voice-Studio-Deployment/")
    print("\n🚀 To start the application:")
    print("   1. Go to ./AI-Voice-Studio-Deployment/ folder")
    print("   2. Double-click '0-Start-All.bat'")
    print("   3. Wait for both servers to start")
    print("   4. Open http://127.0.0.1:3002")
    print("\n📱 Access URLs:")
    print("   Frontend: http://127.0.0.1:3002")
    print("   Backend: http://127.0.0.1:8000")
    print("   Studio: http://127.0.0.1:3002/vi/studio")
    print("   API Docs: http://127.0.0.1:8000/docs")
    
    return True

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
