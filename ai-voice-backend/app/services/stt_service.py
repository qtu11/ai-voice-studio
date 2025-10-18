import os
import logging
from pathlib import Path
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class STTService:
    def __init__(self) -> None:
        self.use_real_stt = os.getenv("USE_REAL_STT", "false").lower() == "true"
        self.model_size = os.getenv("WHISPER_MODEL", "small")
        self.device = os.getenv("WHISPER_DEVICE", "cpu")
        self.compute_type = os.getenv("WHISPER_COMPUTE_TYPE", "int8")
        self._model = None
        if self.use_real_stt:
            try:
                from faster_whisper import WhisperModel  # type: ignore
                self._model = WhisperModel(self.model_size, device=self.device, compute_type=self.compute_type)
                logger.info(f"Using REAL STT (faster-whisper: {self.model_size}, device={self.device}, type={self.compute_type})")
            except Exception as e:
                logger.warning(f"Failed to init faster-whisper: {e}")
                logger.warning("Falling back to MOCK STT service")
                self.use_real_stt = False
        else:
            logger.info("Using MOCK STT service (development mode)")

    def _transcribe_real(self, file_path: str, language: Optional[str]) -> Dict[str, Any]:
        assert self._model is not None
        segments, info = self._model.transcribe(file_path, language=language)
        text_parts = [seg.text.strip() for seg in segments]
        text = " ".join([t for t in text_parts if t])
        return {
            "text": text,
            "language": info.language,
            "duration": info.duration,
            "words_per_min": None,
            "model": self.model_size,
        }

    def _transcribe_mock(self, file_path: str, language: Optional[str]) -> Dict[str, Any]:
        # Mock: trả về text giả lập
        lang = language or "vi"
        sample = {
            "vi": "Đây là bản chép lời giả lập (mock) từ AI Voice Studio.",
            "en": "This is a mock transcription from AI Voice Studio.",
            "ja": "これはAI Voice Studioのモック文字起こしです。",
        }
        return {
            "text": sample.get(lang, sample["en"]),
            "language": lang,
            "duration": None,
            "words_per_min": None,
            "model": "mock",
        }

    async def transcribe(self, file_path: str, language: Optional[str] = None) -> Dict[str, Any]:
        if self.use_real_stt and self._model is not None:
            return self._transcribe_real(file_path, language)
        return self._transcribe_mock(file_path, language)

stt_service = STTService()
