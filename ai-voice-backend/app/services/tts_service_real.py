"""
AI Voice Studio - TTS Service (Coqui XTTS Real Version)
Sử dụng Coqui XTTS v2 cho TTS offline thật
"""
import os
import uuid
import tempfile
import time
import logging
from pathlib import Path
from typing import Optional, Dict, Any
import torch
import torchaudio
from TTS.api import TTS
from pydub import AudioSegment
import numpy as np

logger = logging.getLogger(__name__)

class TTSRealService:
    def __init__(self):
        self.output_dir = Path("static/output")
        self.output_dir.mkdir(exist_ok=True, parents=True)
        
        # Model paths
        self.model_name = "tts_models/multilingual/multi-dataset/xtts_v2"
        self.model = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        logger.info(f"TTS Service initialized on device: {self.device}")
        
        # Voice samples directory (để clone voice)
        self.voice_samples_dir = Path("data/voice_samples")
        self.voice_samples_dir.mkdir(exist_ok=True, parents=True)
        
        # Danh sách giọng nói hỗ trợ (giữ nguyên như mock)
        self.voices = {
            # Tiếng Việt
            "vi_female_1": {"name": "Linh", "gender": "female", "style": "natural", "sample": "vi_female_1.wav"},
            "vi_female_2": {"name": "Mai", "gender": "female", "style": "soft", "sample": "vi_female_2.wav"},
            "vi_male_1": {"name": "Nam", "gender": "male", "style": "professional", "sample": "vi_male_1.wav"},
            "vi_male_2": {"name": "Hùng", "gender": "male", "style": "warm", "sample": "vi_male_2.wav"},
            
            # Tiếng Anh
            "en_female_1": {"name": "Emma", "gender": "female", "style": "american", "sample": "en_female_1.wav"},
            "en_female_2": {"name": "Sarah", "gender": "female", "style": "british", "sample": "en_female_2.wav"},
            "en_male_1": {"name": "David", "gender": "male", "style": "professional", "sample": "en_male_1.wav"},
            "en_male_2": {"name": "James", "gender": "male", "style": "warm", "sample": "en_male_2.wav"},
            
            # Tiếng Nhật
            "ja_female_1": {"name": "Yuki", "gender": "female", "style": "anime", "sample": "ja_female_1.wav"},
            "ja_male_1": {"name": "Takeshi", "gender": "male", "style": "natural", "sample": "ja_male_1.wav"},
            
            # Tiếng Trung
            "zh_female_1": {"name": "Mei", "gender": "female", "style": "mandarin", "sample": "zh_female_1.wav"},
            "zh_male_1": {"name": "Wei", "gender": "male", "style": "professional", "sample": "zh_male_1.wav"},
            
            # Tiếng Hàn
            "ko_female_1": {"name": "Ji-eun", "gender": "female", "style": "soft", "sample": "ko_female_1.wav"},
            "ko_male_1": {"name": "Min-ho", "gender": "male", "style": "warm", "sample": "ko_male_1.wav"},
            
            # Tiếng Pháp
            "fr_female_1": {"name": "Marie", "gender": "female", "style": "elegant", "sample": "fr_female_1.wav"},
            "fr_male_1": {"name": "Pierre", "gender": "male", "style": "sophisticated", "sample": "fr_male_1.wav"},
            
            # Tiếng Tây Ban Nha
            "es_female_1": {"name": "Carmen", "gender": "female", "style": "passionate", "sample": "es_female_1.wav"},
            "es_male_1": {"name": "Diego", "gender": "male", "style": "energetic", "sample": "es_male_1.wav"},
        }
        
        # Ngôn ngữ hỗ trợ
        self.languages = {
            "vi": "Vietnamese",
            "en": "English", 
            "ja": "Japanese",
            "zh": "Chinese",
            "ko": "Korean",
            "fr": "French",
            "es": "Spanish",
            "de": "German",
            "ru": "Russian",
            "it": "Italian",
            "pt": "Portuguese",
            "th": "Thai",
            "hi": "Hindi",
        }
        
        # Language code mapping cho XTTS
        self.xtts_language_map = {
            "vi": "vi",
            "en": "en",
            "ja": "ja",
            "zh": "zh",
            "ko": "ko",
            "fr": "fr",
            "es": "es",
            "de": "de",
            "ru": "ru",
            "it": "it",
            "pt": "pt",
            "th": "th",
            "hi": "hi",
        }

    async def initialize_model(self):
        """Khởi tạo Coqui XTTS model"""
        if self.model is not None:
            logger.info("TTS model already initialized")
            return
        
        try:
            logger.info(f"Loading XTTS model: {self.model_name}")
            logger.info("This may take a few minutes on first run...")
            
            # Load model
            self.model = TTS(self.model_name, gpu=torch.cuda.is_available())
            
            logger.info(f"XTTS model loaded successfully on {self.device}")
            
        except Exception as e:
            logger.error(f"Failed to load XTTS model: {e}")
            logger.error("Falling back to mock mode. Install TTS: pip install TTS")
            raise

    async def generate_speech(
        self,
        text: str,
        language: str = "vi",
        voice: str = "vi_female_1", 
        emotion: str = "neutral",
        speed: float = 1.0,
        pitch: float = 0.0,
        style: str = "natural",
        output_format: str = "mp3"
    ) -> Dict[str, Any]:
        """
        Tạo giọng nói từ văn bản sử dụng Coqui XTTS
        """
        try:
            # Khởi tạo model nếu chưa có
            if self.model is None:
                await self.initialize_model()
            
            # Validate inputs
            if voice not in self.voices:
                voice = "vi_female_1"
            
            if language not in self.languages:
                language = "vi"
            
            # Map language code
            xtts_lang = self.xtts_language_map.get(language, "en")
            
            # Tạo file output unique
            file_id = str(uuid.uuid4())
            output_file = self.output_dir / f"{file_id}.wav"
            
            logger.info(f"Generating speech for text length: {len(text)}, voice: {voice}, language: {xtts_lang}")
            
            start_time = time.time()
            
            # Lấy voice sample path
            voice_sample_path = self.voice_samples_dir / self.voices[voice]["sample"]
            
            # Nếu không có voice sample, dùng speaker_wav=None (XTTS sẽ dùng giọng mặc định)
            speaker_wav = str(voice_sample_path) if voice_sample_path.exists() else None
            
            # Generate speech với XTTS
            self.model.tts_to_file(
                text=text,
                language=xtts_lang,
                file_path=str(output_file),
                speaker_wav=speaker_wav,  # Voice cloning (nếu có sample)
            )
            
            processing_time = time.time() - start_time
            
            # Apply post-processing (speed, pitch, emotion)
            audio = AudioSegment.from_wav(str(output_file))
            
            # Apply speed
            if speed != 1.0:
                audio = audio._spawn(audio.raw_data, overrides={
                    "frame_rate": int(audio.frame_rate * speed)
                }).set_frame_rate(audio.frame_rate)
            
            # Apply pitch (simplified - thay đổi sample rate)
            if pitch != 0.0:
                # pitch shift: +1 semitone ≈ +5.9% sample rate
                pitch_factor = 1.0 + (pitch * 0.059)
                audio = audio._spawn(audio.raw_data, overrides={
                    "frame_rate": int(audio.frame_rate * pitch_factor)
                }).set_frame_rate(audio.frame_rate)
            
            # Apply emotion (volume adjustment)
            if emotion != "neutral":
                emotion_volume_map = {
                    "happy": 1.1,
                    "sad": 0.9,
                    "angry": 1.2,
                    "excited": 1.15,
                    "calm": 0.95,
                }
                volume_multiplier = emotion_volume_map.get(emotion, 1.0)
                audio = audio + (20 * np.log10(volume_multiplier))
            
            # Save processed audio
            audio.export(str(output_file), format="wav")
            
            # Convert to requested format
            if output_format != "wav":
                final_file = self.output_dir / f"{file_id}.{output_format}"
                audio.export(str(final_file), format=output_format)
                output_file = final_file
            
            # Get audio duration
            duration = len(audio) / 1000.0  # seconds
            
            return {
                "url": f"/static/output/{file_id}.{output_format}",
                "duration": duration,
                "metadata": {
                    "voice_used": self.voices[voice]["name"],
                    "language": language,
                    "emotion": emotion,
                    "speed": speed,
                    "pitch": pitch,
                    "style": style,
                    "format": output_format,
                    "size_kb": round(output_file.stat().st_size / 1024, 2),
                    "text_length": len(text),
                    "processing_time": round(processing_time, 2),
                    "device": self.device,
                    "mock_mode": False
                }
            }
            
        except Exception as e:
            logger.error(f"TTS generation failed: {e}")
            raise

    def get_available_voices(self, language: str = None) -> Dict[str, Dict]:
        """Lấy danh sách giọng nói có sẵn"""
        if language:
            return {k: v for k, v in self.voices.items() if k.startswith(language)}
        return self.voices

    def get_available_languages(self) -> Dict[str, str]:
        """Lấy danh sách ngôn ngữ hỗ trợ"""
        return self.languages

    def get_voice_preview_url(self, voice_id: str) -> str:
        """Lấy URL preview cho giọng nói"""
        return f"/static/previews/{voice_id}.mp3"
    
    def upload_voice_sample(self, voice_id: str, audio_file: bytes) -> bool:
        """
        Upload voice sample để clone giọng
        
        Args:
            voice_id: ID của giọng (ví dụ: "vi_female_1")
            audio_file: Audio file bytes (WAV/MP3, 3-10 giây)
        
        Returns:
            bool: True nếu thành công
        """
        try:
            # Validate voice_id
            if voice_id not in self.voices:
                logger.error(f"Invalid voice_id: {voice_id}")
                return False
            
            # Save voice sample
            voice_sample_path = self.voice_samples_dir / self.voices[voice_id]["sample"]
            
            with open(voice_sample_path, "wb") as f:
                f.write(audio_file)
            
            logger.info(f"Voice sample uploaded for {voice_id}: {voice_sample_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to upload voice sample: {e}")
            return False

# Global instance
tts_service_real = TTSRealService()

