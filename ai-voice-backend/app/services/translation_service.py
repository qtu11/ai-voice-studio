"""
AI Voice Studio - Translation Service
Dịch thuật tự động và nhận diện ngôn ngữ
"""
import logging
from typing import Dict, Optional, Tuple
from langdetect import detect, DetectorFactory, LangDetectException
from deep_translator import GoogleTranslator, MicrosoftTranslator

logger = logging.getLogger(__name__)

class TranslationService:
    def __init__(self):
        # Set seed for consistent language detection
        DetectorFactory.seed = 0
        
        # Mapping ngôn ngữ
        self.language_mapping = {
            'vi': 'Vietnamese',
            'en': 'English',
            'ja': 'Japanese', 
            'zh': 'Chinese',
            'ko': 'Korean',
            'fr': 'French',
            'es': 'Spanish',
            'de': 'German',
            'ru': 'Russian',
            'it': 'Italian',
            'pt': 'Portuguese',
            'th': 'Thai',
            'hi': 'Hindi',
            'ar': 'Arabic',
            'nl': 'Dutch',
            'sv': 'Swedish',
            'no': 'Norwegian',
            'da': 'Danish',
            'fi': 'Finnish',
            'pl': 'Polish',
            'cs': 'Czech',
            'sk': 'Slovak',
            'hu': 'Hungarian',
            'ro': 'Romanian',
            'bg': 'Bulgarian',
            'hr': 'Croatian',
            'sl': 'Slovenian',
            'et': 'Estonian',
            'lv': 'Latvian',
            'lt': 'Lithuanian',
            'mt': 'Maltese',
            'ga': 'Irish',
            'cy': 'Welsh',
            'eu': 'Basque',
            'ca': 'Catalan',
            'gl': 'Galician',
        }
        
        # Supported translation services
        self.translators = {
            'google': GoogleTranslator,
            'microsoft': MicrosoftTranslator,
        }

    async def detect_language(self, text: str) -> Tuple[str, float]:
        """
        Nhận diện ngôn ngữ của văn bản
        Returns: (language_code, confidence)
        """
        try:
            if not text or len(text.strip()) < 3:
                return 'unknown', 0.0
            
            # Clean text for better detection
            clean_text = text.strip()[:500]  # Limit length for detection
            
            detected_lang = detect(clean_text)
            confidence = 0.8  # Mock confidence, langdetect doesn't provide confidence
            
            return detected_lang, confidence
            
        except LangDetectException as e:
            logger.warning(f"Language detection failed: {e}")
            return 'unknown', 0.0
        except Exception as e:
            logger.error(f"Error in language detection: {e}")
            return 'unknown', 0.0

    async def translate_text(
        self, 
        text: str, 
        target_language: str, 
        source_language: Optional[str] = None,
        service: str = 'google'
    ) -> Dict[str, any]:
        """
        Dịch văn bản sang ngôn ngữ đích
        """
        try:
            if not text or not text.strip():
                return {
                    "translated_text": "",
                    "source_language": source_language or "unknown",
                    "target_language": target_language,
                    "confidence": 0.0,
                    "service": service
                }
            
            # Auto-detect source language if not provided
            if not source_language:
                source_language, _ = await self.detect_language(text)
            
            # Don't translate if source and target are the same
            if source_language == target_language:
                return {
                    "translated_text": text,
                    "source_language": source_language,
                    "target_language": target_language,
                    "confidence": 1.0,
                    "service": "no_translation_needed"
                }
            
            # Translate using selected service
            if service not in self.translators:
                service = 'google'  # Fallback to Google
            
            translator_class = self.translators[service]
            
            if service == 'google':
                translator = translator_class(source=source_language, target=target_language)
            else:
                translator = translator_class(source=source_language, target=target_language)
            
            # Handle long text by splitting
            if len(text) > 4000:  # Google Translate limit
                translated_parts = []
                chunks = self._split_text(text, max_length=3500)
                
                for chunk in chunks:
                    if chunk.strip():
                        translated_chunk = translator.translate(chunk)
                        translated_parts.append(translated_chunk)
                
                translated_text = " ".join(translated_parts)
            else:
                translated_text = translator.translate(text)
            
            return {
                "translated_text": translated_text,
                "source_language": source_language,
                "target_language": target_language,
                "confidence": 0.9,  # Mock confidence
                "service": service,
                "original_length": len(text),
                "translated_length": len(translated_text)
            }
            
        except Exception as e:
            logger.error(f"Translation failed: {e}")
            raise

    async def translate_and_tts(
        self,
        text: str,
        target_language: str,
        target_voice: str,
        **tts_params
    ) -> Dict[str, any]:
        """
        Dịch văn bản và tạo TTS trong một bước
        """
        try:
            # Detect source language
            source_language, confidence = await self.detect_language(text)
            
            # Translate text
            translation_result = await self.translate_text(
                text, target_language, source_language
            )
            
            # Prepare TTS parameters
            tts_params.update({
                'text': translation_result['translated_text'],
                'language': target_language,
                'voice': target_voice,
            })
            
            return {
                "translation": translation_result,
                "tts_params": tts_params,
                "original_text": text,
                "detected_language": source_language,
                "detection_confidence": confidence
            }
            
        except Exception as e:
            logger.error(f"Translate and TTS failed: {e}")
            raise

    def _split_text(self, text: str, max_length: int = 3500) -> list:
        """Chia text thành các đoạn nhỏ"""
        if len(text) <= max_length:
            return [text]
        
        chunks = []
        current_chunk = ""
        
        # Split by sentences first
        sentences = text.split('. ')
        
        for sentence in sentences:
            if len(current_chunk + sentence) > max_length and current_chunk:
                chunks.append(current_chunk.strip())
                current_chunk = sentence
            else:
                current_chunk += sentence + ". " if current_chunk else sentence + ". "
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks

    def get_supported_languages(self) -> Dict[str, str]:
        """Lấy danh sách ngôn ngữ hỗ trợ"""
        return self.language_mapping

    def get_translation_services(self) -> list:
        """Lấy danh sách dịch vụ dịch thuật"""
        return list(self.translators.keys())

    def is_language_supported(self, language_code: str) -> bool:
        """Kiểm tra ngôn ngữ có được hỗ trợ không"""
        return language_code in self.language_mapping

    async def batch_translate(
        self,
        texts: list,
        target_language: str,
        source_language: Optional[str] = None
    ) -> list:
        """
        Dịch hàng loạt nhiều văn bản
        """
        results = []
        
        for text in texts:
            try:
                result = await self.translate_text(text, target_language, source_language)
                results.append(result)
            except Exception as e:
                logger.error(f"Batch translation failed for text: {e}")
                results.append({
                    "translated_text": text,  # Fallback to original
                    "source_language": source_language or "unknown",
                    "target_language": target_language,
                    "confidence": 0.0,
                    "service": "failed",
                    "error": str(e)
                })
        
        return results

# Global instance
translation_service = TranslationService()
