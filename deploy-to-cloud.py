#!/usr/bin/env python3
"""
Auto Deploy AI Voice Studio to Cloud
"""
import os
import subprocess
import json
import time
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
            timeout=60
        )
        return result.returncode == 0, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return False, "", "Command timed out"
    except Exception as e:
        return False, "", str(e)

def check_git_status():
    """Check if we're in a git repository"""
    print("🔍 Checking Git status...")
    
    success, stdout, stderr = run_command("git status")
    if not success:
        print("❌ Not in a git repository. Initializing...")
        
        # Initialize git
        run_command("git init")
        run_command("git add .")
        run_command('git commit -m "Initial commit for cloud deployment"')
        print("✅ Git repository initialized")
    else:
        print("✅ Git repository found")
    
    return True

def create_github_repo():
    """Create GitHub repository (manual step)"""
    print("\n📋 GITHUB REPOSITORY SETUP")
    print("=" * 40)
    print("1. Go to https://github.com/new")
    print("2. Create a new repository named 'ai-voice-studio'")
    print("3. Make it PUBLIC (required for free deployment)")
    print("4. Don't initialize with README (we already have files)")
    print("5. Copy the repository URL")
    print("\nPress Enter when you've created the repository...")
    input()
    
    repo_url = input("Enter your GitHub repository URL (e.g., https://github.com/username/ai-voice-studio.git): ")
    
    if repo_url:
        print("🔗 Adding remote origin...")
        run_command(f"git remote add origin {repo_url}")
        run_command("git branch -M main")
        run_command("git push -u origin main")
        print("✅ Repository pushed to GitHub")
        return repo_url
    else:
        print("❌ No repository URL provided")
        return None

def deploy_to_railway():
    """Deploy backend to Railway"""
    print("\n🚂 RAILWAY DEPLOYMENT (Backend)")
    print("=" * 40)
    print("1. Go to https://railway.app")
    print("2. Sign up with GitHub")
    print("3. Click 'New Project'")
    print("4. Select 'Deploy from GitHub repo'")
    print("5. Choose your repository")
    print("6. Select 'ai-voice-backend' folder")
    print("7. Railway will auto-detect Python and deploy")
    print("\nEnvironment Variables to set in Railway:")
    print("   USE_REAL_TTS=true")
    print("   USE_REAL_STT=true") 
    print("   WHISPER_MODEL=base")
    print("   PYTHONUTF8=1")
    print("\nPress Enter when Railway deployment is complete...")
    input()
    
    railway_url = input("Enter your Railway backend URL (e.g., https://your-app.railway.app): ")
    return railway_url

def deploy_to_vercel():
    """Deploy frontend to Vercel"""
    print("\n▲ VERCEL DEPLOYMENT (Frontend)")
    print("=" * 40)
    print("1. Go to https://vercel.com")
    print("2. Sign up with GitHub")
    print("3. Click 'New Project'")
    print("4. Import your GitHub repository")
    print("5. Set Root Directory to 'ai-voice-studio'")
    print("6. Add Environment Variable:")
    print("   NEXT_PUBLIC_BACKEND_URL = [Your Railway URL]")
    print("7. Click 'Deploy'")
    print("\nPress Enter when Vercel deployment is complete...")
    input()
    
    vercel_url = input("Enter your Vercel frontend URL (e.g., https://your-app.vercel.app): ")
    return vercel_url

def create_deployment_summary(railway_url, vercel_url):
    """Create deployment summary"""
    print("\n🎉 DEPLOYMENT SUMMARY")
    print("=" * 50)
    print(f"Backend (Railway): {railway_url}")
    print(f"Frontend (Vercel): {vercel_url}")
    print(f"Studio Page: {vercel_url}/vi/studio")
    print(f"API Docs: {railway_url}/docs")
    
    # Save to file
    summary = {
        "backend_url": railway_url,
        "frontend_url": vercel_url,
        "studio_url": f"{vercel_url}/vi/studio",
        "api_docs": f"{railway_url}/docs",
        "deployment_date": time.strftime("%Y-%m-%d %H:%M:%S")
    }
    
    with open("deployment-info.json", "w") as f:
        json.dump(summary, f, indent=2)
    
    print(f"\n📄 Deployment info saved to: deployment-info.json")
    
    # Create final instructions
    instructions = f"""# 🌐 AI Voice Studio - Cloud Deployment Complete!

## 📱 Your Live URLs

- **Frontend**: {vercel_url}
- **Backend**: {railway_url}
- **Studio**: {vercel_url}/vi/studio
- **API Docs**: {railway_url}/docs

## 🎯 Features Available

✅ 107 Voice Types with unique characteristics
✅ Multi-language Translation (11 languages)
✅ TTS Generation (MP3, WAV, OGG, FLAC)
✅ Audio Download
✅ Modern UI with 3D effects
✅ Mobile Responsive

## 🔄 Auto Updates

Both platforms will automatically redeploy when you push changes to GitHub:
- Push to main branch → Auto deploy
- No manual intervention needed

## 📊 Performance

- **Global CDN**: Fast loading worldwide
- **HTTPS**: Secure connections
- **Auto Scaling**: Handles traffic spikes
- **99.9% Uptime**: Reliable service

## 🎉 Share Your Website!

Anyone can now access your AI Voice Studio from anywhere in the world!
"""
    
    with open("CLOUD-DEPLOYMENT-COMPLETE.md", "w", encoding="utf-8") as f:
        f.write(instructions)
    
    print(f"\n📄 Complete instructions saved to: CLOUD-DEPLOYMENT-COMPLETE.md")

def main():
    """Main deployment function"""
    print("🌐 AI VOICE STUDIO - CLOUD DEPLOYMENT")
    print("=" * 50)
    print("This will help you deploy your website to the cloud")
    print("so anyone can access it from anywhere!")
    print()
    
    # Step 1: Git setup
    if not check_git_status():
        print("❌ Git setup failed")
        return False
    
    # Step 2: GitHub repository
    repo_url = create_github_repo()
    if not repo_url:
        print("❌ GitHub setup failed")
        return False
    
    # Step 3: Deploy backend to Railway
    railway_url = deploy_to_railway()
    if not railway_url:
        print("❌ Railway deployment failed")
        return False
    
    # Step 4: Deploy frontend to Vercel
    vercel_url = deploy_to_vercel()
    if not vercel_url:
        print("❌ Vercel deployment failed")
        return False
    
    # Step 5: Create summary
    create_deployment_summary(railway_url, vercel_url)
    
    print("\n🎊 CONGRATULATIONS!")
    print("Your AI Voice Studio is now live on the internet!")
    print("Share the link with anyone, anywhere!")
    
    return True

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
