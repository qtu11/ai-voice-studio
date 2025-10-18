from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from ..services.pipeline_service import pipeline_service

router = APIRouter()


@router.post("/upload")
async def pipeline_upload(
    file: UploadFile = File(...),
    language: str = Form("vi"),
    voice: str = Form("vi_female_1"),
    emotion: str = Form("neutral"),
    speed: float = Form(1.0),
    pitch: float = Form(0.0),
    output_format: str = Form("mp3"),
):
    content = await file.read()
    job_id = pipeline_service.start_job(
        file_content=content,
        filename=file.filename,
        language=language,
        voice=voice,
        emotion=emotion,
        speed=speed,
        pitch=pitch,
        fmt=output_format,
    )
    return {"job_id": job_id, "status": "started"}


@router.get("/progress/{job_id}")
def pipeline_progress(job_id: str):
    return pipeline_service.progress(job_id)


@router.post("/cancel/{job_id}")
def pipeline_cancel(job_id: str):
    ok = pipeline_service.cancel_job(job_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Job not found")
    return {"status": "cancelled"}


