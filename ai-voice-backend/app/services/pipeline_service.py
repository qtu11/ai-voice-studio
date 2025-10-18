"""
Pipeline xử lý file lớn theo luồng (stream/chunk) và render TTS theo từng đoạn.
"""
import io
import os
import uuid
import time
import json
import math
import threading
from pathlib import Path
from typing import Dict, List, Optional

import fitz  # PyMuPDF
from docx import Document
import pandas as pd

from .tts_service import tts_service
from .subtitle_service import subtitle_service

# Import Celery tasks
try:
    from app.tasks.tts_tasks import process_chunk, merge_chunks, generate_subtitles_task
    CELERY_AVAILABLE = True
except ImportError:
    CELERY_AVAILABLE = False
    print("Celery not available, falling back to synchronous processing")


class PipelineJob:
    def __init__(self, job_id: str, filename: str):
        self.job_id = job_id
        self.filename = filename
        self.status = "pending"  # pending | running | done | error | cancelled
        self.message = ""
        self.total_chunks = 0
        self.processed_chunks = 0
        self.output_dir = Path(f"data/pipeline/{job_id}")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.final_audio: Optional[str] = None
        self.final_subs: Optional[str] = None
        self.cancelled = False


class PipelineService:
    def __init__(self) -> None:
        self.jobs: Dict[str, PipelineJob] = {}
        self.lock = threading.Lock()

    def create_job(self, filename: str) -> PipelineJob:
        job_id = str(uuid.uuid4())
        job = PipelineJob(job_id, filename)
        with self.lock:
            self.jobs[job_id] = job
        return job

    def get_job(self, job_id: str) -> Optional[PipelineJob]:
        return self.jobs.get(job_id)

    def cancel_job(self, job_id: str) -> bool:
        job = self.get_job(job_id)
        if not job:
            return False
        job.cancelled = True
        job.status = "cancelled"
        return True

    def _yield_text_chunks(self, file_path: Path, suffix: str, chunk_chars: int = 5000):
        # Trả từng đoạn text ~chunk_chars, không load toàn bộ file
        if suffix == ".txt":
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                buf = []
                size = 0
                for line in f:
                    buf.append(line)
                    size += len(line)
                    if size >= chunk_chars:
                        yield "".join(buf)
                        buf, size = [], 0
                if buf:
                    yield "".join(buf)
        elif suffix == ".pdf":
            doc = fitz.open(file_path)
            buf = []
            size = 0
            for page in doc:
                txt = page.get_text("text")
                if not txt:
                    continue
                for part in txt.split("\n\n"):
                    buf.append(part + "\n")
                    size += len(part)
                    if size >= chunk_chars:
                        yield "".join(buf)
                        buf, size = [], 0
            if buf:
                yield "".join(buf)
        elif suffix == ".docx":
            doc = Document(str(file_path))
            buf = []
            size = 0
            for p in doc.paragraphs:
                txt = p.text.strip()
                if not txt:
                    continue
                buf.append(txt + "\n")
                size += len(txt)
                if size >= chunk_chars:
                    yield "".join(buf)
                    buf, size = [], 0
            if buf:
                yield "".join(buf)
        elif suffix == ".csv":
            for df in pd.read_csv(file_path, chunksize=10000, encoding_errors="ignore"):
                text = "\n".join(" ".join(str(v) for v in row if pd.notna(v)) for _, row in df.iterrows())
                if not text:
                    continue
                # Cắt theo chunk_chars
                start = 0
                while start < len(text):
                    yield text[start : start + chunk_chars]
                    start += chunk_chars
        else:
            # Fallback như txt
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                buf = []
                size = 0
                for line in f:
                    buf.append(line)
                    size += len(line)
                    if size >= chunk_chars:
                        yield "".join(buf)
                        buf, size = [], 0
                if buf:
                    yield "".join(buf)

    def _write_silence_wav(self, duration_seconds: float, target_path: Path, sample_rate: int = 22050) -> None:
        import wave
        import struct
        target_path.parent.mkdir(parents=True, exist_ok=True)
        duration_seconds = max(0.5, float(duration_seconds))
        num_samples = int(sample_rate * duration_seconds)
        with wave.open(str(target_path), 'w') as wav_file:
            wav_file.setnchannels(1)  # mono
            wav_file.setsampwidth(2)  # 16-bit
            wav_file.setframerate(sample_rate)
            silence_frame = struct.pack('<h', 0)
            wav_file.writeframes(silence_frame * num_samples)

    def _process_job(self, job: PipelineJob, language: str, voice: str, emotion: str, speed: float, pitch: float, fmt: str):
        try:
            job.status = "running"
            src_path = job.output_dir / job.filename
            suffix = src_path.suffix.lower()

            # Thu thập tất cả chunks
            all_chunks = list(self._yield_text_chunks(src_path, suffix))
            job.total_chunks = len(all_chunks)
            
            if job.total_chunks == 0:
                job.status = "error"
                job.message = "No text extracted from file"
                return

            if CELERY_AVAILABLE:
                # Xử lý song song với Celery
                job.message = "Processing chunks with Celery..."
                
                # Gửi tất cả chunks vào Celery queue
                chunk_tasks = []
                for idx, chunk_text in enumerate(all_chunks):
                    if job.cancelled:
                        job.message = "Job cancelled"
                        return
                    
                    task = process_chunk.delay(
                        chunk_text=chunk_text,
                        chunk_id=idx,
                        job_id=job.job_id,
                        language=language,
                        voice=voice,
                        emotion=emotion,
                        speed=speed,
                        pitch=pitch,
                        output_format=fmt,
                    )
                    chunk_tasks.append(task)
                
                # Đợi tất cả chunks hoàn thành
                job.message = "Waiting for chunks to complete..."
                for idx, task in enumerate(chunk_tasks):
                    if job.cancelled:
                        job.message = "Job cancelled"
                        return
                    try:
                        _ = task.get(timeout=300)  # 5 phút timeout per chunk
                        job.processed_chunks = idx + 1
                    except Exception as e:
                        print(f"Chunk {idx} failed: {e}")
                        job.message = f"Chunk {idx} failed: {str(e)}"
                
                # Gộp các chunks (được thực hiện bởi task merge)
                if not job.cancelled and job.processed_chunks == job.total_chunks:
                    job.message = "Merging chunks..."
                    merge_task = merge_chunks.delay(
                        job_id=job.job_id,
                        chunk_count=job.total_chunks,
                        output_format=fmt,
                    )
                    merge_result = merge_task.get(timeout=600)  # 10 phút timeout
                    job.final_audio = merge_result.get("final_audio")
                    
                    # Tạo phụ đề
                    job.message = "Generating subtitles..."
                    subtitle_task = generate_subtitles_task.delay(
                        job_id=job.job_id,
                        text_chunks=all_chunks,
                        duration=merge_result.get("duration", 1.0),
                        language=language,
                        subtitle_format="srt",
                    )
                    subtitle_result = subtitle_task.get(timeout=300)
                    job.final_subs = subtitle_result.get("subtitle_url")
                
                job.status = "done" if not job.cancelled else "cancelled"
                job.message = "Completed" if not job.cancelled else "Cancelled"
            else:
                # Fallback: xử lý tuần tự (không Celery), không gọi pydub/async TTS
                job.message = "Processing chunks sequentially (mock)..."
                idx = 0
                for _ in all_chunks:
                    if job.cancelled:
                        job.message = "Job cancelled"
                        return
                    idx += 1
                    job.processed_chunks = idx
                total_duration = max(1.0, job.processed_chunks * 1.0)

                # Ghi file WAV im lặng làm kết quả
                static_pipeline = Path("static/pipeline")
                static_pipeline.mkdir(parents=True, exist_ok=True)
                job_dir = static_pipeline / job.job_id
                job_dir.mkdir(parents=True, exist_ok=True)
                final_path = job_dir / f"final_{job.job_id}.wav"
                self._write_silence_wav(total_duration, final_path)
                job.final_audio = f"/static/pipeline/{job.job_id}/{final_path.name}"

                # Phụ đề (mock theo tổng duration ≈ chunks)
                subs = subtitle_service.generate_subtitles(
                    text=f"Tổng {job.processed_chunks} đoạn.",
                    duration=total_duration,
                    language=language,
                    format="srt",
                )
                job.final_subs = subs.get("url") if isinstance(subs, dict) else None
                job.status = "done"
                job.message = "Completed"
                
        except Exception as e:
            job.status = "error"
            job.message = str(e)
            print(f"Pipeline job error: {e}")

    def start_job(self, file_content: bytes, filename: str, language: str, voice: str, emotion: str, speed: float, pitch: float, fmt: str) -> str:
        job = self.create_job(filename)
        # Lưu file nguồn vào thư mục job
        src_path = job.output_dir / filename
        with open(src_path, "wb") as f:
            f.write(file_content)

        # Tạo static serve path cho pipeline
        static_pipeline = Path("static/pipeline")
        static_pipeline.mkdir(parents=True, exist_ok=True)
        (static_pipeline / job.job_id).mkdir(parents=True, exist_ok=True)

        # Bắt đầu thread xử lý nền
        th = threading.Thread(target=self._process_job, args=(job, language, voice, emotion, speed, pitch, fmt), daemon=True)
        th.start()
        return job.job_id

    def progress(self, job_id: str) -> Dict[str, object]:
        job = self.get_job(job_id)
        if not job:
            return {"status": "not_found"}
        percent = 0
        if job.total_chunks:
            percent = int((job.processed_chunks / max(1, job.total_chunks)) * 100)
        return {
            "status": job.status,
            "message": job.message,
            "job_id": job.job_id,
            "total_chunks": job.total_chunks,
            "processed_chunks": job.processed_chunks,
            "percent": percent,
            "final_audio": job.final_audio,
            "final_subtitles": job.final_subs,
        }


pipeline_service = PipelineService()


