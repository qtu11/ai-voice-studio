"""
AI Voice Studio - TTS Service
Tự động chọn Mock hoặc Real TTS dựa trên biến môi trường USE_REAL_TTS
"""
import os
import uuid
import tempfile
import time
import random
from pathlib import Path
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)

# Kiểm tra biến môi trường để quyết định dùng TTS thật hay mock
USE_REAL_TTS = os.getenv("USE_REAL_TTS", "false").lower() == "true"

if USE_REAL_TTS:
    try:
        from .tts_service_real import tts_service_real as tts_service
        logger.info("Using REAL TTS service (Coqui XTTS)")
    except ImportError as e:
        logger.warning(f"Failed to import real TTS service: {e}")
        logger.warning("Falling back to MOCK TTS service")
        USE_REAL_TTS = False
else:
    logger.info("Using MOCK TTS service (development mode)")

from .audio_convert import convert_audio  # dùng convert đa định dạng

class TTSService:
    def __init__(self):
        self.output_dir = Path("static/output")
        self.output_dir.mkdir(exist_ok=True)
        
        # Load voice library từ JSON
        self.voice_library = self._load_voice_library()
        
        # Danh sách giọng nói hỗ trợ (fallback)
        self.voices = {
            # Tiếng Việt
            "vi_female_1": {"name": "Linh", "gender": "female", "style": "natural"},
            "vi_female_2": {"name": "Mai", "gender": "female", "style": "soft"},
            "vi_male_1": {"name": "Nam", "gender": "male", "style": "professional"},
            "vi_male_2": {"name": "Hùng", "gender": "male", "style": "warm"},
            
            # Tiếng Anh
            "en_female_1": {"name": "Emma", "gender": "female", "style": "american"},
            "en_female_2": {"name": "Sarah", "gender": "female", "style": "british"},
            "en_male_1": {"name": "David", "gender": "male", "style": "professional"},
            "en_male_2": {"name": "James", "gender": "male", "style": "warm"},
            
            # Tiếng Nhật
            "ja_female_1": {"name": "Yuki", "gender": "female", "style": "anime"},
            "ja_male_1": {"name": "Takeshi", "gender": "male", "style": "natural"},
            
            # Tiếng Trung
            "zh_female_1": {"name": "Mei", "gender": "female", "style": "mandarin"},
            "zh_male_1": {"name": "Wei", "gender": "male", "style": "professional"},
            
            # Tiếng Hàn
            "ko_female_1": {"name": "Ji-eun", "gender": "female", "style": "soft"},
            "ko_male_1": {"name": "Min-ho", "gender": "male", "style": "warm"},
            
            # Tiếng Pháp
            "fr_female_1": {"name": "Marie", "gender": "female", "style": "elegant"},
            "fr_male_1": {"name": "Pierre", "gender": "male", "style": "sophisticated"},
            
            # Tiếng Tây Ban Nha
            "es_female_1": {"name": "Carmen", "gender": "female", "style": "passionate"},
            "es_male_1": {"name": "Diego", "gender": "male", "style": "energetic"},

            # Tiếng Đức
            "de_female_1": {"name": "Anna", "gender": "female", "style": "professional"},
            "de_male_1": {"name": "Markus", "gender": "male", "style": "warm"},

            # Tiếng Nga
            "ru_female_1": {"name": "Sofia", "gender": "female", "style": "natural"},
            "ru_male_1": {"name": "Dmitri", "gender": "male", "style": "professional"},
            
            # Tiếng Ý
            "it_female_1": {"name": "Laura", "gender": "female", "style": "natural"},
            "it_male_1": {"name": "Giovanni", "gender": "male", "style": "professional"},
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
        }

    async def initialize_model(self):
        """Khởi tạo model TTS (mock)"""
        logger.info("Mock TTS model initialized (development mode)")
        # Trong production, sẽ load Coqui XTTS model ở đây
    
    def _load_voice_library(self):
        """Load voice library từ JSON file"""
        try:
            import json
            voice_lib_path = Path(__file__).parent.parent.parent / "voice_library.json"
            if voice_lib_path.exists():
                with open(voice_lib_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # Tạo dict mapping voice_id -> voice_info
                    voices = {}
                    for lang_data in data.get("voices", {}).values():
                        for voice in lang_data.get("voices", []):
                            voices[voice["id"]] = voice
                    return voices
            else:
                logger.warning(f"Voice library not found at {voice_lib_path}")
                return {}
        except Exception as e:
            logger.error(f"Error loading voice library: {e}")
            return {}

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
        Tạo giọng nói từ văn bản (mock version)
        """
        try:
            await self.initialize_model()
            
            # Validate inputs
            if voice not in self.voice_library and voice not in self.voices:
                voice = "vi_linh_female_1"
            
            if language not in self.languages:
                language = "vi"
            
            # ID và đường dẫn
            file_id = str(uuid.uuid4())
            wav_path = self.output_dir / f"{file_id}.wav"
            base_output = self.output_dir / f"{file_id}"
            
            logger.info(f"Mock generating speech for text length: {len(text)}")
            
            # Mock processing time & duration ước tính
            processing_time = max(1.0, len(text) / 1000)
            duration = max(0.3, len(text) / 15)  # ~15 ký tự/giây
            sample_rate = 22050
            samples = int(duration * sample_rate)
            
            # Tạo file WAV với đặc trưng riêng theo voice
            import wave
            import struct
            import hashlib
            import math
            
            # Lấy thông tin voice từ voice_library
            voice_info = self.voice_library.get(voice, self.voices.get(voice, {}))
            voice_style = voice_info.get("style", "natural")
            voice_gender = voice_info.get("gender", "neutral")
            voice_name = voice_info.get("name", "Unknown")
            
            # Tạo seed từ voice ID để có variation
            voice_seed = int(hashlib.md5(voice.encode()).hexdigest()[:8], 16)
            random.seed(voice_seed)
            
            with wave.open(str(wav_path), 'w') as wav_file:
                wav_file.setnchannels(1)  # Mono
                wav_file.setsampwidth(2)  # 16-bit
                wav_file.setframerate(sample_rate)
                wav_file.setnframes(samples)
                
                # Tạo audio data với đặc trưng theo style và gender
                audio_data = []
                
                # Base frequency theo gender
                if voice_gender == "female":
                    base_freq = 220 + (voice_seed % 80)  # 220-300 Hz (nữ cao hơn)
                elif voice_gender == "male":
                    base_freq = 120 + (voice_seed % 60)  # 120-180 Hz (nam thấp hơn)
                else:
                    base_freq = 180 + (voice_seed % 70)  # 180-250 Hz (trung tính)
                
                # Modulation theo style
                style_mod = 1.0
                if "robotic" in voice_style.lower():
                    style_mod = 0.3  # Âm robot
                    base_freq += 50
                elif "deep" in voice_style.lower():
                    style_mod = 0.7
                    base_freq *= 0.8
                elif "high" in voice_style.lower() or "cute" in voice_style.lower():
                    style_mod = 1.3
                    base_freq *= 1.2
                elif "emotional" in voice_style.lower():
                    style_mod = 1.1
                
                for i in range(samples):
                    # Tạo wave pattern phức tạp hơn
                    time = i / sample_rate
                    
                    # Fundamental frequency
                    freq1 = base_freq * style_mod
                    
                    # Harmonics cho âm thanh tự nhiên hơn
                    freq2 = freq1 * 2
                    freq3 = freq1 * 3
                    
                    # Amplitude modulation
                    amp_mod = 0.5 + 0.3 * math.sin(2 * math.pi * 0.5 * time)  # Tremolo nhẹ
                    
                    # Tạo wave
                    wave1 = math.sin(2 * math.pi * freq1 * time) * 0.6
                    wave2 = math.sin(2 * math.pi * freq2 * time) * 0.3
                    wave3 = math.sin(2 * math.pi * freq3 * time) * 0.1
                    
                    # Combine waves
                    combined = (wave1 + wave2 + wave3) * amp_mod
                    
                    # Apply style-specific effects
                    if "robotic" in voice_style.lower():
                        # Square wave cho robot
                        combined = 1 if combined > 0 else -1
                    elif "whisper" in voice_style.lower():
                        # Giảm amplitude cho whisper
                        combined *= 0.3
                    elif "strong" in voice_style.lower():
                        # Tăng amplitude cho strong
                        combined *= 1.2
                    
                    # Convert to 16-bit sample
                    sample = int(combined * 8000)  # Amplitude
                    sample = max(-32768, min(32767, sample))  # Clamp
                    audio_data.append(sample)
                
                silence_data = struct.pack('<' + 'h' * len(audio_data), *audio_data)
                wav_file.writeframes(silence_data)
            
            # Convert theo output_format (mp3/ogg/flac/wav)
            fmt = (output_format or "mp3").lower()
            final_file = convert_audio(str(wav_path), str(base_output), fmt)
            final_path = Path(final_file)
            
            return {
                "url": f"/static/output/{final_path.name}",
                "duration": duration,
                "metadata": {
                    "voice_used": voice_name,
                    "voice_id": voice,
                    "language": language,
                    "emotion": emotion,
                    "speed": speed,
                    "pitch": pitch,
                    "style": style,
                    "format": fmt,
                    "size_kb": round(final_path.stat().st_size / 1024, 2),
                    "text_length": len(text),
                    "processing_time": round(processing_time, 2),
                    "mock_mode": True
                }
            }
            
        except Exception as e:
            logger.error(f"Mock TTS generation failed: {e}")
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

# Global instance (chỉ tạo nếu chưa import từ real service)
if not USE_REAL_TTS:
    tts_service = TTSService()