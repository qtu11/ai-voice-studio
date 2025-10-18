from fastapi import APIRouter, HTTPException, BackgroundTasks, UploadFile, File, Form
from typing import Optional
from ..schemas.tts import TtsRequest, TtsResponse
from ..services.tts_service import tts_service
from ..services.file_service import file_service
from ..services.translation_service import translation_service
from ..services.history_service import history_service
from ..services.subtitle_service import subtitle_service
from ..services.voice_library_service import voice_library_service
from ..services.preview_service import preview_service
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/render", response_model=TtsResponse)
async def render_tts(req: TtsRequest, background_tasks: BackgroundTasks):
    """
    Tạo giọng nói từ văn bản sử dụng Coqui XTTS
    """
    try:
        if not req.text.strip():
            raise HTTPException(status_code=400, detail="Text không được để trống")

        if len(req.text) > 10000000:  # 10M từ
            raise HTTPException(status_code=400, detail="Văn bản quá dài (tối đa 10M từ)")

        logger.info(f"Generating TTS for text length: {len(req.text)}")
        
        # Gọi TTS service
        result = await tts_service.generate_speech(
            text=req.text,
            language=req.language or "vi",
            voice=req.voice or "vi_linh_female_1",
            emotion=req.emotion or "neutral",
            speed=req.speed or 1.0,
            pitch=req.pitch or 0.0,
            style=req.style or "natural",
            output_format=req.output_format or "mp3"
        )

        # Lưu vào lịch sử
        await history_service.save_tts_record(
            text=req.text,
            language=req.language or "vi",
            voice=req.voice or "vi_linh_female_1",
            emotion=req.emotion or "neutral",
            speed=req.speed or 1.0,
            pitch=req.pitch or 0.0,
            style=req.style or "natural",
            output_format=req.output_format or "mp3",
            audio_url=result["url"],
            duration=result["duration"],
            metadata=result["metadata"]
        )

        return TtsResponse(
            url=result["url"],
            duration=result["duration"],
            metadata=result["metadata"]
        )
    except Exception as e:
        logger.error(f"TTS generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Lỗi tạo giọng nói: {str(e)}")


@router.post("/generate-previews")
async def generate_voice_previews(
    languages: Optional[str] = None,
    overwrite: bool = False,
    limit: Optional[int] = None,
    format: str = "mp3",
):
    """Sinh file preview cho toàn bộ voice (hoặc theo ngôn ngữ, cách nhau bởi dấu phẩy).
    Ví dụ: languages="vi,en,ja"
    """
    try:
        langs_list = [s.strip() for s in languages.split(",")] if languages else None
        stats = await preview_service.generate_previews(
            languages=langs_list,
            overwrite=overwrite,
            limit=limit,
            output_format=format,
        )
        return {"message": "ok", **stats}
    except Exception as e:
        logger.error(f"Failed to generate previews: {e}")
        raise HTTPException(status_code=500, detail=f"Lỗi tạo preview: {str(e)}")


@router.get("/voices-legacy")
async def get_available_voices(language: str = None):
    """Lấy danh sách giọng nói có sẵn (legacy từ tts_service)"""
    try:
        voices = tts_service.get_available_voices(language)
        return {"voices": voices}
    except Exception as e:
        logger.error(f"Failed to get voices: {e}")
        raise HTTPException(status_code=500, detail="Lỗi lấy danh sách giọng nói")


@router.get("/languages-legacy")
async def get_available_languages():
    """Lấy danh sách ngôn ngữ hỗ trợ (legacy từ tts_service)"""
    try:
        languages = tts_service.get_available_languages()
        return {"languages": languages}
    except Exception as e:
        logger.error(f"Failed to get languages: {e}")
        raise HTTPException(status_code=500, detail="Lỗi lấy danh sách ngôn ngữ")


@router.post("/extract-text")
async def extract_text_from_file(file: UploadFile = File(...)):
    """Trích xuất văn bản từ file upload"""
    try:
        # Validate file (không giới hạn kích thước, chỉ kiểm tra định dạng)
        file_ext = file.filename.split('.')[-1].lower()
        if file_ext not in ['txt', 'pdf', 'docx', 'csv', 'xlsx']:
            raise HTTPException(
                status_code=400, 
                detail=f"Định dạng file không hỗ trợ: .{file_ext}"
            )
        
        # Đọc file content
        file_content = await file.read()
        
        # Trích xuất văn bản
        result = await file_service.extract_text_from_file(file_content, file.filename)
        
        return result
        
    except Exception as e:
        logger.error(f"File extraction failed: {e}")
        raise HTTPException(status_code=500, detail=f"Lỗi trích xuất văn bản: {str(e)}")


@router.get("/supported-formats")
async def get_supported_formats():
    """Lấy danh sách định dạng file hỗ trợ"""
    try:
        formats = file_service.get_supported_formats()
        return {"formats": formats}
    except Exception as e:
        logger.error(f"Failed to get supported formats: {e}")
        raise HTTPException(status_code=500, detail="Lỗi lấy danh sách định dạng hỗ trợ")


@router.post("/translate")
async def translate_text(
    text: str = Form(...),
    target_language: str = Form(...),
    source_language: Optional[str] = Form(None),
    service: str = Form("google")
):
    """Dịch văn bản sang ngôn ngữ đích"""
    try:
        if not text.strip():
            raise HTTPException(status_code=400, detail="Văn bản không được để trống")
        
        result = await translation_service.translate_text(
            text, target_language, source_language, service
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Translation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Lỗi dịch thuật: {str(e)}")


@router.post("/detect-language")
async def detect_language(text: str):
    """Nhận diện ngôn ngữ của văn bản"""
    try:
        if not text.strip():
            raise HTTPException(status_code=400, detail="Văn bản không được để trống")
        
        language, confidence = await translation_service.detect_language(text)
        
        return {
            "language": language,
            "confidence": confidence,
            "language_name": translation_service.language_mapping.get(language, "Unknown")
        }
        
    except Exception as e:
        logger.error(f"Language detection failed: {e}")
        raise HTTPException(status_code=500, detail=f"Lỗi nhận diện ngôn ngữ: {str(e)}")


@router.post("/translate-and-tts")
async def translate_and_tts(
    text: str,
    target_language: str,
    target_voice: str,
    **tts_params
):
    """Dịch văn bản và chuẩn bị tham số TTS"""
    try:
        if not text.strip():
            raise HTTPException(status_code=400, detail="Văn bản không được để trống")
        
        result = await translation_service.translate_and_tts(
            text, target_language, target_voice, **tts_params
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Translate and TTS failed: {e}")
        raise HTTPException(status_code=500, detail=f"Lỗi dịch thuật và TTS: {str(e)}")


@router.get("/translation-services")
async def get_translation_services():
    """Lấy danh sách dịch vụ dịch thuật"""
    try:
        services = translation_service.get_translation_services()
        languages = translation_service.get_supported_languages()
        
        return {
            "services": services,
            "languages": languages
        }
        
    except Exception as e:
        logger.error(f"Failed to get translation services: {e}")
        raise HTTPException(status_code=500, detail="Lỗi lấy danh sách dịch vụ dịch thuật")


# History endpoints
@router.get("/history")
async def get_history(
    limit: int = 50,
    offset: int = 0,
    language: Optional[str] = None,
    voice: Optional[str] = None,
    emotion: Optional[str] = None,
    search: Optional[str] = None
):
    """Lấy lịch sử TTS"""
    try:
        result = await history_service.get_history(
            limit=limit,
            offset=offset,
            language=language,
            voice=voice,
            emotion=emotion,
            search_text=search
        )
        return result
        
    except Exception as e:
        logger.error(f"Failed to get history: {e}")
        raise HTTPException(status_code=500, detail="Lỗi lấy lịch sử")


@router.get("/history/{record_id}")
async def get_history_record(record_id: str):
    """Lấy chi tiết một bản ghi lịch sử"""
    try:
        record = await history_service.get_record_by_id(record_id)
        if not record:
            raise HTTPException(status_code=404, detail="Không tìm thấy bản ghi")
        
        return record
        
    except Exception as e:
        logger.error(f"Failed to get history record: {e}")
        raise HTTPException(status_code=500, detail="Lỗi lấy bản ghi lịch sử")


@router.delete("/history/{record_id}")
async def delete_history_record(record_id: str):
    """Xóa bản ghi lịch sử"""
    try:
        success = await history_service.delete_record(record_id)
        if not success:
            raise HTTPException(status_code=404, detail="Không tìm thấy bản ghi để xóa")
        
        return {"message": "Đã xóa bản ghi thành công"}
        
    except Exception as e:
        logger.error(f"Failed to delete history record: {e}")
        raise HTTPException(status_code=500, detail="Lỗi xóa bản ghi lịch sử")


@router.get("/history/statistics")
async def get_history_statistics():
    """Lấy thống kê lịch sử TTS"""
    try:
        stats = await history_service.get_statistics()
        return stats
        
    except Exception as e:
        logger.error(f"Failed to get history statistics: {e}")
        raise HTTPException(status_code=500, detail="Lỗi lấy thống kê lịch sử")


@router.get("/history/export/{format}")
async def export_history(format: str = "json"):
    """Xuất lịch sử ra file"""
    try:
        if format not in ["json", "csv"]:
            raise HTTPException(status_code=400, detail="Định dạng không hỗ trợ (json, csv)")
        
        export_data = await history_service.export_history(format)
        
        return {
            "format": format,
            "data": export_data,
            "exported_at": "2024-01-01T00:00:00Z"
        }
        
    except Exception as e:
        logger.error(f"Failed to export history: {e}")
        raise HTTPException(status_code=500, detail="Lỗi xuất lịch sử")


# Subtitle endpoints
@router.post("/generate-subtitles")
async def generate_subtitles(
    text: str,
    duration: float,
    language: str = "vi",
    format: str = "srt"
):
    """Tạo phụ đề SRT/VTT từ văn bản và thời lượng audio"""
    try:
        if not text.strip():
            raise HTTPException(status_code=400, detail="Văn bản không được để trống")
        
        if duration <= 0:
            raise HTTPException(status_code=400, detail="Thời lượng phải lớn hơn 0")
        
        if format.lower() not in subtitle_service.get_supported_formats():
            raise HTTPException(status_code=400, detail="Định dạng không hỗ trợ (srt, vtt)")
        
        result = await subtitle_service.generate_subtitles(
            text=text,
            duration=duration,
            language=language,
            format=format
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Subtitle generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Lỗi tạo phụ đề: {str(e)}")


@router.get("/subtitle-formats")
async def get_subtitle_formats():
    """Lấy danh sách định dạng phụ đề hỗ trợ"""
    try:
        formats = subtitle_service.get_supported_formats()
        languages = subtitle_service.get_supported_languages()
        
        return {
            "formats": formats,
            "languages": languages
        }
        
    except Exception as e:
        logger.error(f"Failed to get subtitle formats: {e}")
        raise HTTPException(status_code=500, detail="Lỗi lấy danh sách định dạng phụ đề")

# Voice Library Endpoints
@router.get("/voices")
async def get_all_voices():
    """Lấy tất cả giọng nói có sẵn"""
    try:
        voices_data = voice_library_service.get_all_voices()
        return voices_data
    except Exception as e:
        logger.error(f"Error getting voices: {e}")
        raise HTTPException(status_code=500, detail=f"Lỗi lấy danh sách giọng nói: {str(e)}")

@router.get("/voices/languages")
async def get_supported_languages():
    """Lấy danh sách ngôn ngữ được hỗ trợ"""
    try:
        languages = voice_library_service.get_supported_languages()
        return {"languages": languages}
    except Exception as e:
        logger.error(f"Error getting languages: {e}")
        raise HTTPException(status_code=500, detail=f"Lỗi lấy danh sách ngôn ngữ: {str(e)}")

@router.get("/voices/language/{language}")
async def get_voices_by_language(language: str):
    """Lấy giọng nói theo ngôn ngữ"""
    try:
        voices = voice_library_service.get_voices_by_language(language)
        return {"language": language, "voices": voices}
    except Exception as e:
        logger.error(f"Error getting voices for language {language}: {e}")
        raise HTTPException(status_code=500, detail=f"Lỗi lấy giọng nói cho ngôn ngữ {language}: {str(e)}")

@router.get("/voices/search")
async def search_voices(
    q: Optional[str] = None,
    gender: Optional[str] = None,
    age_group: Optional[str] = None,
    language: Optional[str] = None
):
    """Tìm kiếm giọng nói"""
    try:
        filters = {}
        if gender:
            filters["gender"] = gender
        if age_group:
            filters["age_group"] = age_group
        if language:
            filters["language"] = language
        
        voices = voice_library_service.search_voices(q or "", filters)
        return {"query": q, "filters": filters, "results": voices}
    except Exception as e:
        logger.error(f"Error searching voices: {e}")
        raise HTTPException(status_code=500, detail=f"Lỗi tìm kiếm giọng nói: {str(e)}")

@router.get("/voices/{voice_id}")
async def get_voice_by_id(voice_id: str):
    """Lấy thông tin giọng nói theo ID"""
    try:
        voice = voice_library_service.get_voice_by_id(voice_id)
        if not voice:
            raise HTTPException(status_code=404, detail=f"Không tìm thấy giọng nói với ID: {voice_id}")
        return voice
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting voice {voice_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Lỗi lấy thông tin giọng nói: {str(e)}")

@router.get("/voices/popular")
async def get_popular_voices(limit: int = 10):
    """Lấy giọng nói phổ biến"""
    try:
        voices = voice_library_service.get_popular_voices(limit)
        return {"popular_voices": voices}
    except Exception as e:
        logger.error(f"Error getting popular voices: {e}")
        raise HTTPException(status_code=500, detail=f"Lỗi lấy giọng nói phổ biến: {str(e)}")

@router.get("/voices/categories")
async def get_voice_categories():
    """Lấy danh mục và thống kê giọng nói"""
    try:
        categories = voice_library_service.get_voice_categories()
        return categories
    except Exception as e:
        logger.error(f"Error getting voice categories: {e}")
        raise HTTPException(status_code=500, detail=f"Lỗi lấy danh mục giọng nói: {str(e)}")

@router.get("/voices/statistics")
async def get_voice_statistics():
    """Lấy thống kê thư viện giọng nói"""
    try:
        stats = voice_library_service.get_voice_statistics()
        return stats
    except Exception as e:
        logger.error(f"Error getting voice statistics: {e}")
        raise HTTPException(status_code=500, detail=f"Lỗi lấy thống kê giọng nói: {str(e)}")


