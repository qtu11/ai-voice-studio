"""
Celery tasks cho TTS processing.
"""
from celery import Task
from pathlib import Path
import uuid
import time

from celery_app import celery_app
from app.services.tts_service import tts_service


class TTSChunkTask(Task):
    """Base task cho TTS chunk processing với retry logic."""
    autoretry_for = (Exception,)
    retry_kwargs = {"max_retries": 3, "countdown": 60}
    retry_backoff = True
    retry_backoff_max = 600
    retry_jitter = True


@celery_app.task(base=TTSChunkTask, bind=True, name="app.tasks.tts_tasks.process_chunk")
def process_chunk(
    self,
    chunk_text: str,
    chunk_id: int,
    job_id: str,
    language: str,
    voice: str,
    emotion: str,
    speed: float,
    pitch: float,
    output_format: str,
):
    """
    Xử lý một chunk text thành audio.
    
    Args:
        chunk_text: Nội dung text của chunk
        chunk_id: ID của chunk (để đặt tên file)
        job_id: ID của job tổng thể
        language: Ngôn ngữ
        voice: Giọng nói
        emotion: Cảm xúc
        speed: Tốc độ
        pitch: Cao độ
        output_format: Định dạng output (mp3/wav)
    
    Returns:
        dict: Metadata của chunk đã xử lý
    """
    try:
        # Đảm bảo thư mục output tồn tại
        output_dir = Path(f"data/pipeline/{job_id}")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        chunk_filename = f"chunk_{chunk_id:06d}.{output_format}"
        chunk_path = output_dir / chunk_filename
        
        # Gọi TTS service (mock hoặc thật)
        result = tts_service.generate_speech(
            text=chunk_text,
            language=language,
            voice=voice,
            emotion=emotion,
            speed=speed,
            pitch=pitch,
            style="studio",
            output_format=output_format,
        )
        
        # Mock TTS trả về dict với url, ta cần copy file thực tế
        # Hoặc nếu TTS service trả về bytes, lưu trực tiếp
        if isinstance(result, dict) and "url" in result:
            # Mock: tạo file silence placeholder
            from pydub import AudioSegment
            silence = AudioSegment.silent(duration=1000)  # 1 giây
            silence.export(chunk_path, format=output_format)
        else:
            # Nếu result là bytes, lưu trực tiếp
            with open(chunk_path, "wb") as f:
                f.write(result)
        
        return {
            "chunk_id": chunk_id,
            "status": "completed",
            "path": str(chunk_path),
            "duration": 1.0,  # Mock duration
            "size_bytes": chunk_path.stat().st_size if chunk_path.exists() else 0,
        }
    
    except Exception as e:
        # Log error và raise để Celery retry
        print(f"Error processing chunk {chunk_id} of job {job_id}: {e}")
        raise


@celery_app.task(bind=True, name="app.tasks.tts_tasks.merge_chunks")
def merge_chunks(
    self,
    job_id: str,
    chunk_count: int,
    output_format: str,
):
    """
    Gộp các chunks đã xử lý thành file audio cuối cùng.
    
    Args:
        job_id: ID của job
        chunk_count: Số lượng chunks
        output_format: Định dạng output (mp3/wav)
    
    Returns:
        dict: Metadata của file cuối cùng
    """
    try:
        from pydub import AudioSegment
        
        output_dir = Path(f"data/pipeline/{job_id}")
        chunks_dir = output_dir
        
        # Tìm tất cả chunk files
        chunk_files = sorted(chunks_dir.glob(f"chunk_*.{output_format}"))
        
        if not chunk_files:
            raise ValueError(f"No chunk files found in {chunks_dir}")
        
        # Gộp audio
        combined = AudioSegment.empty()
        for chunk_file in chunk_files:
            audio = AudioSegment.from_file(chunk_file, format=output_format)
            combined += audio
            # Thêm khoảng nghỉ ngắn giữa các chunk (250ms)
            combined += AudioSegment.silent(duration=250)
        
        # Export file cuối cùng
        final_filename = f"final_{job_id}.{output_format}"
        final_path = output_dir / final_filename
        combined.export(final_path, format=output_format)
        
        # Tạo symlink/copy vào static để serve
        static_pipeline = Path("static/pipeline")
        static_pipeline.mkdir(parents=True, exist_ok=True)
        (static_pipeline / job_id).mkdir(parents=True, exist_ok=True)
        
        import shutil
        shutil.copy2(final_path, static_pipeline / job_id / final_filename)
        
        return {
            "status": "completed",
            "final_audio": f"/static/pipeline/{job_id}/{final_filename}",
            "duration": len(combined) / 1000.0,  # seconds
            "size_bytes": final_path.stat().st_size,
            "chunk_count": len(chunk_files),
        }
    
    except Exception as e:
        print(f"Error merging chunks for job {job_id}: {e}")
        raise


@celery_app.task(bind=True, name="app.tasks.tts_tasks.generate_subtitles")
def generate_subtitles_task(
    self,
    job_id: str,
    text_chunks: list,
    duration: float,
    language: str,
    subtitle_format: str,
):
    """
    Tạo phụ đề từ các text chunks.
    
    Args:
        job_id: ID của job
        text_chunks: List các text chunks
        duration: Tổng thời lượng audio
        language: Ngôn ngữ
        subtitle_format: Định dạng (srt/vtt)
    
    Returns:
        dict: Metadata của file phụ đề
    """
    try:
        from app.services.subtitle_service import subtitle_service
        
        # Ghép tất cả chunks thành text đầy đủ
        full_text = "\n\n".join(text_chunks)
        
        # Gọi subtitle service
        result = subtitle_service.generate_subtitles(
            text=full_text,
            duration=duration,
            language=language,
            format=subtitle_format,
        )
        
        return {
            "status": "completed",
            "subtitle_url": result.get("url"),
            "format": subtitle_format,
        }
    
    except Exception as e:
        print(f"Error generating subtitles for job {job_id}: {e}")
        raise

