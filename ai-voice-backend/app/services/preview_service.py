import os
import shutil
from pathlib import Path
from typing import Dict, List, Optional, Set
import logging

from .voice_library_service import voice_library_service
from .tts_service import tts_service

logger = logging.getLogger(__name__)


class PreviewService:
    def __init__(self):
        self.previews_dir = Path("static/previews")
        self.previews_dir.mkdir(parents=True, exist_ok=True)
        # Câu mẫu mặc định theo ngôn ngữ
        self.default_sample_text: Dict[str, str] = {
            "vi": "Xin chào! Đây là giọng nói mẫu từ AI Voice Studio.",
            "en": "Hello! This is a sample voice from AI Voice Studio.",
            "ja": "こんにちは！これはAI Voice Studioのサンプルボイスです。",
            "zh": "你好！这是来自AI Voice Studio的示例语音。",
            "ko": "안녕하세요! 이것은 AI Voice Studio의 샘플 음성입니다.",
            "fr": "Bonjour! Ceci est une voix d'exemple d'AI Voice Studio.",
            "es": "¡Hola! Esta es una voz de muestra de AI Voice Studio.",
            "de": "Hallo! Dies ist eine Beispielstimme von AI Voice Studio.",
            "ru": "Здравствуйте! Это образец голоса AI Voice Studio.",
            "it": "Ciao! Questa è una voce di esempio di AI Voice Studio.",
            "special": "This is a special effect sample from AI Voice Studio.",
        }

    def _ensure_dir(self) -> None:
        self.previews_dir.mkdir(parents=True, exist_ok=True)

    def _pick_text_for_language(self, language: str) -> str:
        return self.default_sample_text.get(language, self.default_sample_text["en"])

    async def generate_previews(
        self,
        languages: Optional[List[str]] = None,
        overwrite: bool = False,
        limit: Optional[int] = None,
        output_format: str = "mp3",
    ) -> Dict[str, int]:
        """Sinh preview cho tất cả (hoặc theo danh sách ngôn ngữ) trong voice_library.
        Trả về thống kê số lượng: { generated, skipped }.
        """
        self._ensure_dir()
        all_voices = voice_library_service.get_all_voices()
        voices_list = all_voices.get("voices", [])

        # Lọc theo ngôn ngữ nếu có
        if languages:
            language_set: Set[str] = set(languages)
            voices_list = [v for v in voices_list if v.get("language") in language_set]

        generated = 0
        skipped = 0

        for voice in voices_list[: (limit or len(voices_list))]:
            voice_id = voice.get("id")
            language = voice.get("language", "en")
            target_path = self.previews_dir / f"{voice_id}.{output_format}"

            if target_path.exists() and not overwrite:
                skipped += 1
                continue

            sample_text = voice.get("sample_text") or self._pick_text_for_language(language)

            try:
                # Gọi TTS để sinh file (mock/real tuỳ config)
                result = await tts_service.generate_speech(
                    text=sample_text,
                    language=language,
                    voice=voice_id,  # nếu không tồn tại trong mock, service sẽ fallback
                    emotion="neutral",
                    speed=1.0,
                    pitch=0.0,
                    style=voice.get("style") or "natural",
                    output_format=output_format,
                )
                url = result.get("url")  # dạng /static/output/xxx.mp3
                if not url:
                    raise RuntimeError("No URL returned from TTS service")

                # Sao chép sang previews với đúng tên voice_id
                src = Path(url.lstrip("/"))  # bỏ dấu /
                if not src.exists():
                    # Thử đường dẫn tương đối khác
                    src = Path(".") / url.lstrip("/")
                if not src.exists():
                    raise FileNotFoundError(f"Generated file not found: {src}")

                shutil.copyfile(src, target_path)
                generated += 1
                logger.info(f"Generated preview for {voice_id} -> {target_path}")
            except Exception as e:
                logger.error(f"Failed to generate preview for {voice_id}: {e}")
                skipped += 1

        return {"generated": generated, "skipped": skipped}


preview_service = PreviewService()
