import json
import os
from typing import Dict, List, Optional, Any
from pathlib import Path

class VoiceLibraryService:
    def __init__(self):
        # voice_library.json nằm ở: ai-voice-backend/voice_library.json
        # __file__ -> app/services/voice_library_service.py
        # parent -> services, parent.parent -> app, parent.parent.parent -> ai-voice-backend (root)
        self.voice_library_path = Path(__file__).parent.parent.parent / "voice_library.json"
        self._voice_data = None
        self._load_voice_library()
    
    def _load_voice_library(self):
        """Load voice library from JSON file"""
        try:
            if self.voice_library_path.exists():
                with open(self.voice_library_path, 'r', encoding='utf-8') as f:
                    self._voice_data = json.load(f)
            else:
                # Fallback to default voices if file doesn't exist
                self._voice_data = self._get_default_voices()
        except Exception as e:
            print(f"Error loading voice library: {e}")
            self._voice_data = self._get_default_voices()
    
    def _get_default_voices(self) -> Dict[str, Any]:
        """Fallback default voices if voice_library.json is not available"""
        return {
            "version": "1.0.0",
            "total_voices": 10,
            "languages": ["vi", "en"],
            "voices": {
                "vi": {
                    "language": "Vietnamese",
                    "voices": [
                        {
                            "id": "vi_linh_female_1",
                            "name": "Linh",
                            "gender": "female",
                            "accent": "Northern",
                            "style": "gentle, emotional",
                            "description": "Bắc – nhẹ nhàng, truyền cảm",
                            "tags": ["gentle", "emotional", "northern", "female"],
                            "recommended_for": ["storytelling", "audiobook", "presentation"]
                        }
                    ]
                }
            }
        }
    
    def get_all_voices(self) -> Dict[str, Any]:
        """Get all voices data"""
        return self._voice_data
    
    def get_voices_by_language(self, language: str) -> List[Dict[str, Any]]:
        """Get voices filtered by language"""
        if not self._voice_data or "voices" not in self._voice_data:
            return []
        
        language_voices = self._voice_data["voices"].get(language, {})
        return language_voices.get("voices", [])
    
    def get_voice_by_id(self, voice_id: str) -> Optional[Dict[str, Any]]:
        """Get specific voice by ID"""
        if not self._voice_data or "voices" not in self._voice_data:
            return None
        
        for lang_data in self._voice_data["voices"].values():
            for voice in lang_data.get("voices", []):
                if voice.get("id") == voice_id:
                    return voice
        return None
    
    def get_supported_languages(self) -> List[str]:
        """Get list of supported languages"""
        if not self._voice_data or "languages" not in self._voice_data:
            return ["vi", "en"]
        return self._voice_data["languages"]
    
    def get_voice_categories(self) -> Dict[str, Any]:
        """Get voice categories and statistics"""
        if not self._voice_data or "categories" not in self._voice_data:
            return {}
        return self._voice_data["categories"]
    
    def search_voices(self, query: str, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Search voices by query and filters"""
        if not self._voice_data or "voices" not in self._voice_data:
            return []
        
        results = []
        query_lower = query.lower() if query else ""
        
        for lang_data in self._voice_data["voices"].values():
            for voice in lang_data.get("voices", []):
                # Text search
                if query_lower:
                    searchable_text = " ".join([
                        voice.get("name", ""),
                        voice.get("description", ""),
                        voice.get("style", ""),
                        voice.get("accent", ""),
                        " ".join(voice.get("tags", [])),
                        " ".join(voice.get("recommended_for", []))
                    ]).lower()
                    
                    if query_lower not in searchable_text:
                        continue
                
                # Apply filters
                if filters:
                    if "gender" in filters and voice.get("gender") != filters["gender"]:
                        continue
                    if "age_group" in filters and voice.get("age_group") != filters["age_group"]:
                        continue
                    if "language" in filters:
                        # Find which language this voice belongs to
                        voice_lang = None
                        for lang, lang_data in self._voice_data["voices"].items():
                            if voice in lang_data.get("voices", []):
                                voice_lang = lang
                                break
                        if voice_lang != filters["language"]:
                            continue
                
                results.append(voice)
        
        return results
    
    def get_popular_voices(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get most popular voices (placeholder for future implementation)"""
        # For now, return first few voices from each language
        if not self._voice_data or "voices" not in self._voice_data:
            return []
        
        popular = []
        for lang_data in self._voice_data["voices"].values():
            voices = lang_data.get("voices", [])
            popular.extend(voices[:2])  # Take first 2 from each language
            if len(popular) >= limit:
                break
        
        return popular[:limit]
    
    def get_voice_statistics(self) -> Dict[str, Any]:
        """Get voice library statistics"""
        if not self._voice_data:
            return {}
        
        stats = {
            "total_voices": self._voice_data.get("total_voices", 0),
            "total_languages": len(self._voice_data.get("languages", [])),
            "version": self._voice_data.get("version", "1.0.0"),
            "last_updated": self._voice_data.get("usage_stats", {}).get("last_updated", "")
        }
        
        # Add category stats if available
        if "categories" in self._voice_data:
            stats["categories"] = self._voice_data["categories"]
        
        return stats

# Global instance
voice_library_service = VoiceLibraryService()
