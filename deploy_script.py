#!/usr/bin/env python3
"""
Auto Deploy Script cho AI Voice Studio
"""
import os
import subprocess
import time
import shutil
from pathlib import Path

def run_command(command, cwd=None):
    """Run command and return result"""
    try:
        result = subprocess.run(
            command, 
            shell=True, 
            cwd=cwd, 
            capture_output=True, 
            text=True,
            timeout=300
        )
        return result.returncode == 0, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return False, "", "Command timed out"
    except Exception as e:
        return False, "", str(e)

def build_frontend():
    """Build frontend for production"""
    print("🔨 Building Frontend...")
    
    # Install dependencies
    success, stdout, stderr = run_command("npm install --no-audit --no-fund --legacy-peer-deps", "ai-voice-studio")
    if not success:
        print(f"❌ npm install failed: {stderr}")
        return False
    
    # Build for production
    success, stdout, stderr = run_command("npm run build", "ai-voice-studio")
    if not success:
        print(f"❌ npm build failed: {stderr}")
        return False
    
    print("✅ Frontend built successfully")
    return True

def prepare_backend():
    """Prepare backend for production"""
    print("🔧 Preparing Backend...")
    
    # Check if requirements.txt exists
    if not Path("ai-voice-backend/requirements.txt").exists():
        print("❌ requirements.txt not found")
        return False
    
    # Install Python dependencies
    success, stdout, stderr = run_command("pip install -r requirements.txt", "ai-voice-backend")
    if not success:
        print(f"❌ pip install failed: {stderr}")
        return False
    
    print("✅ Backend prepared successfully")
    return True

def create_deployment_structure():
    """Create deployment directory structure"""
    print("📁 Creating deployment structure...")
    
    deploy_dir = Path("deployment")
    if deploy_dir.exists():
        shutil.rmtree(deploy_dir)
    
    deploy_dir.mkdir()
    
    # Copy backend
    backend_deploy = deploy_dir / "backend"
    shutil.copytree("ai-voice-backend", backend_deploy)
    
    # Copy frontend build
    frontend_deploy = deploy_dir / "frontend"
    shutil.copytree("ai-voice-studio/.next", frontend_deploy)
    
    # Copy static files
    static_deploy = deploy_dir / "static"
    shutil.copytree("ai-voice-studio/public", static_deploy)
    
    print("✅ Deployment structure created")
    return True

def create_startup_scripts():
    """Create startup scripts for deployment"""
    print("📝 Creating startup scripts...")
    
    deploy_dir = Path("deployment")
    
    # Backend startup script
    backend_script = deploy_dir / "start_backend.bat"
    with open(backend_script, 'w') as f:
        f.write("""@echo off
echo Starting AI Voice Studio Backend...
cd backend
py -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
pause
""")
    
    # Frontend startup script
    frontend_script = deploy_dir / "start_frontend.bat"
    with open(frontend_script, 'w') as f:
        f.write("""@echo off
echo Starting AI Voice Studio Frontend...
cd frontend
npm start
pause
""")
    
    # Combined startup script
    combined_script = deploy_dir / "start_all.bat"
    with open(combined_script, 'w') as f:
        f.write("""@echo off
echo Starting AI Voice Studio...
echo.
echo Starting Backend...
start "Backend" cmd /k "cd backend && py -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
timeout /t 5 /nobreak >nul
echo.
echo Starting Frontend...
start "Frontend" cmd /k "cd frontend && npm start"
echo.
echo AI Voice Studio is starting...
echo Backend: http://localhost:8000
echo Frontend: http://localhost:3000
echo Studio: http://localhost:3000/vi/studio
pause
""")
    
    # Create README
    readme = deploy_dir / "README.md"
    with open(readme, 'w', encoding='utf-8') as f:
        f.write("""# AI Voice Studio - Deployment

## 🚀 Quick Start

1. **Start All Services**: Double-click `start_all.bat`
2. **Start Backend Only**: Double-click `start_backend.bat`
3. **Start Frontend Only**: Double-click `start_frontend.bat`

## 📱 Access URLs

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **Studio**: http://localhost:3000/vi/studio

## 🎯 Features

- ✅ 107 Voice Types with unique characteristics
- ✅ Multi-language Translation (11 languages)
- ✅ TTS Generation (MP3, WAV, OGG, FLAC)
- ✅ Audio Download
- ✅ Modern UI with 3D effects
- ✅ Responsive Design

## 🎵 Voice Examples

- **Linh** (vi_linh_female_1) - gentle, emotional
- **Mai** (vi_mai_female_2) - warm, friendly
- **Nam** (vi_nam_male_1) - clear, strong
- **Sophia US** (en_sophia_us_female_3) - bright, youthful
- **Hana** (ja_hana_female_1) - gentle, graceful

## 🔧 Requirements

- Python 3.8+
- Node.js 18+
- npm

## 📞 Support

For issues or questions, contact the development team.
""")
    
    print("✅ Startup scripts created")
    return True

def create_production_config():
    """Create production configuration"""
    print("⚙️ Creating production config...")
    
    deploy_dir = Path("deployment")
    
    # Backend production config
    backend_config = deploy_dir / "backend" / ".env.production"
    with open(backend_config, 'w') as f:
        f.write("""# Production Environment Variables
USE_REAL_TTS=true
USE_REAL_STT=true
WHISPER_MODEL=base
PYTHONUTF8=1
""")
    
    # Frontend production config
    frontend_config = deploy_dir / "frontend" / ".env.production"
    with open(frontend_config, 'w') as f:
        f.write("""# Production Environment Variables
NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
NODE_ENV=production
""")
    
    print("✅ Production config created")
    return True

def main():
    """Main deployment function"""
    print("🚀 AI VOICE STUDIO - AUTO DEPLOYMENT")
    print("=" * 50)
    
    steps = [
        ("Prepare Backend", prepare_backend),
        ("Build Frontend", build_frontend),
        ("Create Deployment Structure", create_deployment_structure),
        ("Create Startup Scripts", create_startup_scripts),
        ("Create Production Config", create_production_config),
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
    print("\n📁 Deployment files created in: ./deployment/")
    print("\n🚀 To start the application:")
    print("   1. Go to ./deployment/ folder")
    print("   2. Double-click 'start_all.bat'")
    print("\n📱 Access URLs:")
    print("   Frontend: http://localhost:3000")
    print("   Backend: http://localhost:8000")
    print("   Studio: http://localhost:3000/vi/studio")
    
    return True

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
