from fastapi import APIRouter, UploadFile, File, Form
from fastapi.responses import StreamingResponse, JSONResponse
from io import BytesIO

router = APIRouter()

@router.post('/tts')
async def tts(text: str = Form(None), language: str = Form('vi'), voice: str = Form('female_1'), speed: float = Form(1.0), format: str = Form('mp3')):
    # Placeholder: generate silent audio buffer
    import numpy as np
    import soundfile as sf
    sr = 22050
    duration = 1.0
    data = np.zeros(int(sr*duration), dtype=np.float32)
    buf = BytesIO()
    sf.write(buf, data, sr, format='WAV')
    buf.seek(0)
    return StreamingResponse(buf, media_type='audio/wav')


@router.post('/detect-language')
async def detect_language(text: str = Form(...)):
    from langdetect import detect
    try:
        lang = detect(text)
        return {"language": lang}
    except Exception as e:
        return JSONResponse(status_code=400, content={"error": str(e)})


@router.post('/translate')
async def translate(text: str = Form(...), target: str = Form('en')):
    from deep_translator import GoogleTranslator
    try:
        result = GoogleTranslator(source='auto', target=target).translate(text)
        return {"text": result}
    except Exception as e:
        return JSONResponse(status_code=400, content={"error": str(e)})


@router.post('/extract')
async def extract(file: UploadFile = File(...)):
    import os
    import tempfile
    import fitz  # PyMuPDF
    from docx import Document

    suffix = os.path.splitext(file.filename or "")[1].lower()
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    try:
        text = ""
        if suffix == ".pdf":
            doc = fitz.open(tmp_path)
            for page in doc:
                text += page.get_text()
        elif suffix in (".docx", ".doc"):
            doc = Document(tmp_path)
            text = "\n".join(p.text for p in doc.paragraphs)
        elif suffix in (".txt", ""):
            with open(tmp_path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
        else:
            return JSONResponse(status_code=400, content={"error": "Unsupported file type"})
        return {"text": text}
    finally:
        try:
            os.remove(tmp_path)
        except Exception:
            pass
@router.get('/history')
async def history():
    from .repository import Repository
    with Repository() as repo:
        items = repo.list_conversions()
        return [
            {
                'id': i.id,
                'voice': i.voice,
                'language': i.language,
                'format': i.format,
                'created_at': i.created_at.isoformat(),
            }
            for i in items
        ]
