from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.middleware import Middleware
from starlette.middleware.base import BaseHTTPMiddleware
import logging
import os

from .routers import tts, pipeline
from .routers import stt as stt_router

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    # Tăng giới hạn request body lên 2GB
    app = FastAPI(
        title="AI Voice Studio API", 
        description="Text-to-Speech API sử dụng Coqui XTTS đa ngôn ngữ",
        version="2.0.0",
        # Tăng body size limit lên 2GB
        docs_url="/docs",
        redoc_url="/redoc"
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:3000",
            "http://127.0.0.1:3000",
            "http://localhost:3001",
            "http://127.0.0.1:3001",
            "http://localhost:3002",
            "http://127.0.0.1:3002",
            # Thêm các IP LAN phổ biến khi dev
            "http://0.0.0.0:3001",
            "http://192.168.1.17:3001",
            # Production domains
            "https://*.vercel.app",
            "https://*.netlify.app", 
            "https://*.railway.app",
            "https://*.render.com",
            # Allow all origins for cloud deployment
            "*"
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Static files for audio output
    if not os.path.exists("static"):
        os.makedirs("static")
    app.mount("/static", StaticFiles(directory="static"), name="static")

    @app.get("/")
    async def root():
        return {
            "message": "AI Voice Studio API", 
            "status": "running",
            "version": "2.0.0",
            "features": [
                "Multi-language TTS",
                "Voice customization", 
                "File upload support",
                "Real-time generation"
            ]
        }

    @app.get("/health")
    def health():
        return {"status": "ok"}

    app.include_router(tts.router, prefix="/api/tts", tags=["TTS"]) 
    app.include_router(pipeline.router, prefix="/api/pipeline", tags=["Pipeline"]) 
    app.include_router(stt_router.router, prefix="/api/stt", tags=["STT"]) 
    return app


app = create_app()


