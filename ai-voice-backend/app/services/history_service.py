"""
AI Voice Studio - History Service
Lưu trữ lịch sử tạo giọng nói và metadata
"""
import json
import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class HistoryService:
    def __init__(self):
        self.history_dir = Path("data/history")
        self.history_dir.mkdir(parents=True, exist_ok=True)
        
        self.history_file = self.history_dir / "tts_history.json"
        
        # Initialize history file if not exists
        if not self.history_file.exists():
            self._save_history([])

    def _load_history(self) -> List[Dict[str, Any]]:
        """Load history from file"""
        try:
            with open(self.history_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            logger.error(f"Error loading history: {e}")
            return []

    def _save_history(self, history: List[Dict[str, Any]]) -> None:
        """Save history to file"""
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(history, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Error saving history: {e}")

    async def save_tts_record(
        self,
        text: str,
        language: str,
        voice: str,
        emotion: str,
        speed: float,
        pitch: float,
        style: str,
        output_format: str,
        audio_url: str,
        duration: float,
        metadata: Dict[str, Any],
        audio_file_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """Save TTS generation record to history"""
        try:
            history = self._load_history()
            
            record = {
                "id": str(uuid.uuid4()),
                "timestamp": datetime.now().isoformat(),
                "text": text,
                "text_length": len(text),
                "language": language,
                "voice": voice,
                "emotion": emotion,
                "speed": speed,
                "pitch": pitch,
                "style": style,
                "output_format": output_format,
                "audio_url": audio_url,
                "audio_file_path": audio_file_path,
                "duration": duration,
                "metadata": metadata,
                "tags": self._generate_tags(text, language, voice, emotion),
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat()
            }
            
            # Add to beginning of history (most recent first)
            history.insert(0, record)
            
            # Keep only last 1000 records
            if len(history) > 1000:
                history = history[:1000]
            
            self._save_history(history)
            
            logger.info(f"Saved TTS record: {record['id']}")
            return record
            
        except Exception as e:
            logger.error(f"Error saving TTS record: {e}")
            raise

    async def get_history(
        self,
        limit: int = 50,
        offset: int = 0,
        language: Optional[str] = None,
        voice: Optional[str] = None,
        emotion: Optional[str] = None,
        search_text: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get TTS history with filters"""
        try:
            history = self._load_history()
            
            # Apply filters
            filtered_history = history
            
            if language:
                filtered_history = [h for h in filtered_history if h.get('language') == language]
            
            if voice:
                filtered_history = [h for h in filtered_history if h.get('voice') == voice]
            
            if emotion:
                filtered_history = [h for h in filtered_history if h.get('emotion') == emotion]
            
            if search_text:
                search_lower = search_text.lower()
                filtered_history = [
                    h for h in filtered_history 
                    if search_lower in h.get('text', '').lower()
                ]
            
            # Apply pagination
            total_count = len(filtered_history)
            paginated_history = filtered_history[offset:offset + limit]
            
            return {
                "records": paginated_history,
                "total_count": total_count,
                "limit": limit,
                "offset": offset,
                "has_more": offset + limit < total_count
            }
            
        except Exception as e:
            logger.error(f"Error getting history: {e}")
            raise

    async def get_record_by_id(self, record_id: str) -> Optional[Dict[str, Any]]:
        """Get specific TTS record by ID"""
        try:
            history = self._load_history()
            
            for record in history:
                if record.get('id') == record_id:
                    return record
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting record by ID: {e}")
            raise

    async def delete_record(self, record_id: str) -> bool:
        """Delete TTS record by ID"""
        try:
            history = self._load_history()
            
            original_length = len(history)
            history = [h for h in history if h.get('id') != record_id]
            
            if len(history) < original_length:
                self._save_history(history)
                
                # Also delete audio file if exists
                record = next((h for h in history if h.get('id') == record_id), None)
                if record and record.get('audio_file_path'):
                    audio_path = Path(record['audio_file_path'])
                    if audio_path.exists():
                        audio_path.unlink()
                
                logger.info(f"Deleted TTS record: {record_id}")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error deleting record: {e}")
            raise

    async def update_record_tags(self, record_id: str, tags: List[str]) -> bool:
        """Update tags for a specific record"""
        try:
            history = self._load_history()
            
            for record in history:
                if record.get('id') == record_id:
                    record['tags'] = tags
                    record['updated_at'] = datetime.now().isoformat()
                    self._save_history(history)
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error updating record tags: {e}")
            raise

    async def get_statistics(self) -> Dict[str, Any]:
        """Get statistics about TTS history"""
        try:
            history = self._load_history()
            
            if not history:
                return {
                    "total_records": 0,
                    "total_duration": 0,
                    "total_characters": 0,
                    "languages": {},
                    "voices": {},
                    "emotions": {},
                    "formats": {},
                    "recent_activity": []
                }
            
            # Calculate statistics
            total_records = len(history)
            total_duration = sum(h.get('duration', 0) for h in history)
            total_characters = sum(h.get('text_length', 0) for h in history)
            
            # Language distribution
            languages = {}
            for record in history:
                lang = record.get('language', 'unknown')
                languages[lang] = languages.get(lang, 0) + 1
            
            # Voice distribution
            voices = {}
            for record in history:
                voice = record.get('voice', 'unknown')
                voices[voice] = voices.get(voice, 0) + 1
            
            # Emotion distribution
            emotions = {}
            for record in history:
                emotion = record.get('emotion', 'unknown')
                emotions[emotion] = emotions.get(emotion, 0) + 1
            
            # Format distribution
            formats = {}
            for record in history:
                format_type = record.get('output_format', 'unknown')
                formats[format_type] = formats.get(format_type, 0) + 1
            
            # Recent activity (last 7 days)
            recent_activity = []
            for record in history[:10]:  # Last 10 records
                recent_activity.append({
                    "id": record.get('id'),
                    "timestamp": record.get('timestamp'),
                    "text_preview": record.get('text', '')[:100] + '...' if len(record.get('text', '')) > 100 else record.get('text', ''),
                    "voice": record.get('voice'),
                    "duration": record.get('duration')
                })
            
            return {
                "total_records": total_records,
                "total_duration": round(total_duration, 2),
                "total_characters": total_characters,
                "languages": languages,
                "voices": voices,
                "emotions": emotions,
                "formats": formats,
                "recent_activity": recent_activity
            }
            
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            raise

    def _generate_tags(self, text: str, language: str, voice: str, emotion: str) -> List[str]:
        """Generate automatic tags for a record"""
        tags = []
        
        # Language tag
        tags.append(f"lang:{language}")
        
        # Voice tag
        tags.append(f"voice:{voice}")
        
        # Emotion tag
        tags.append(f"emotion:{emotion}")
        
        # Text length tag
        if len(text) < 100:
            tags.append("length:short")
        elif len(text) < 500:
            tags.append("length:medium")
        else:
            tags.append("length:long")
        
        # Content type tags (simple heuristics)
        text_lower = text.lower()
        if any(word in text_lower for word in ['hello', 'hi', 'greeting']):
            tags.append("type:greeting")
        if any(word in text_lower for word in ['thank', 'thanks']):
            tags.append("type:thanks")
        if any(word in text_lower for word in ['question', '?', 'what', 'how', 'why']):
            tags.append("type:question")
        if any(word in text_lower for word in ['story', 'once', 'upon']):
            tags.append("type:story")
        
        return tags

    async def export_history(self, format: str = "json") -> str:
        """Export history in different formats"""
        try:
            history = self._load_history()
            
            if format == "json":
                return json.dumps(history, indent=2, ensure_ascii=False)
            
            elif format == "csv":
                import csv
                import io
                
                output = io.StringIO()
                if history:
                    writer = csv.DictWriter(output, fieldnames=history[0].keys())
                    writer.writeheader()
                    writer.writerows(history)
                return output.getvalue()
            
            else:
                raise ValueError(f"Unsupported export format: {format}")
                
        except Exception as e:
            logger.error(f"Error exporting history: {e}")
            raise

# Global instance
history_service = HistoryService()
