from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import Optional
from pathlib import Path
import tempfile
import shutil
import logging

from ..services.stt_service import stt_service

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/transcribe")
async def transcribe_audio(file: UploadFile = File(...), language: Optional[str] = None):
    try:
        if not file.filename:
            raise HTTPException(status_code=400, detail="Thiếu file audio")
        suffix = Path(file.filename).suffix.lower()
        if suffix not in [".wav", ".mp3", ".ogg", ".flac", ".m4a"]:
            raise HTTPException(status_code=400, detail="Định dạng không hỗ trợ (wav, mp3, ogg, flac, m4a)")

        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            shutil.copyfileobj(file.file, tmp)
            tmp_path = tmp.name

        result = await stt_service.transcribe(tmp_path, language)
        try:
            Path(tmp_path).unlink(missing_ok=True)
        except Exception:
            pass
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Transcription failed: {e}")
        raise HTTPException(status_code=500, detail=f"Lỗi chuyển giọng nói thành văn bản: {str(e)}")
