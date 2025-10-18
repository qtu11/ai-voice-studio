"""
AI Voice Studio - Subtitle Service
Xuất phụ đề SRT và VTT từ audio và text
"""
import os
import re
from pathlib import Path
from typing import List, Dict, Any, Tuple
import logging

logger = logging.getLogger(__name__)

class SubtitleService:
    def __init__(self):
        self.output_dir = Path("static/subtitles")
        self.output_dir.mkdir(exist_ok=True)

    def generate_subtitles(
        self,
        text: str,
        duration: float,
        language: str = "vi",
        format: str = "srt"
    ) -> Dict[str, Any]:
        """
        Tạo phụ đề từ văn bản và thời lượng audio
        """
        try:
            # Chia văn bản thành các câu
            sentences = self._split_text_into_sentences(text, language)
            
            # Tính thời gian cho từng câu
            subtitle_segments = self._calculate_subtitle_timing(sentences, duration)
            
            # Tạo file phụ đề
            if format.lower() == "srt":
                content = self._generate_srt_content(subtitle_segments)
                file_extension = "srt"
            elif format.lower() == "vtt":
                content = self._generate_vtt_content(subtitle_segments, language)
                file_extension = "vtt"
            else:
                raise ValueError(f"Unsupported subtitle format: {format}")
            
            # Lưu file
            import uuid
            file_id = str(uuid.uuid4())
            file_path = self.output_dir / f"{file_id}.{file_extension}"
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return {
                "url": f"/static/subtitles/{file_id}.{file_extension}",
                "file_path": str(file_path),
                "format": format,
                "language": language,
                "segments_count": len(subtitle_segments),
                "duration": duration,
                "file_size": file_path.stat().st_size
            }
            
        except Exception as e:
            logger.error(f"Error generating subtitles: {e}")
            raise

    def _split_text_into_sentences(self, text: str, language: str) -> List[str]:
        """Chia văn bản thành các câu"""
        if not text.strip():
            return []
        
        # Làm sạch văn bản
        text = text.strip()
        
        # Các pattern chia câu theo ngôn ngữ
        if language in ["vi", "en"]:
            # Tiếng Việt và tiếng Anh
            sentences = re.split(r'[.!?]+', text)
        elif language in ["ja", "zh"]:
            # Tiếng Nhật và tiếng Trung
            sentences = re.split(r'[。！？]', text)
        elif language == "ko":
            # Tiếng Hàn
            sentences = re.split(r'[.!?]', text)
        else:
            # Mặc định
            sentences = re.split(r'[.!?]+', text)
        
        # Lọc và làm sạch
        sentences = [s.strip() for s in sentences if s.strip()]
        
        # Nếu không có câu nào, chia theo độ dài
        if not sentences:
            sentences = self._split_by_length(text, 80)
        
        return sentences

    def _split_by_length(self, text: str, max_length: int) -> List[str]:
        """Chia văn bản theo độ dài"""
        if len(text) <= max_length:
            return [text]
        
        sentences = []
        words = text.split()
        current_sentence = []
        
        for word in words:
            if len(' '.join(current_sentence + [word])) <= max_length:
                current_sentence.append(word)
            else:
                if current_sentence:
                    sentences.append(' '.join(current_sentence))
                current_sentence = [word]
        
        if current_sentence:
            sentences.append(' '.join(current_sentence))
        
        return sentences

    def _calculate_subtitle_timing(
        self, 
        sentences: List[str], 
        total_duration: float
    ) -> List[Dict[str, Any]]:
        """Tính thời gian hiển thị cho từng câu phụ đề"""
        if not sentences:
            return []
        
        # Tính tổng độ dài văn bản
        total_chars = sum(len(sentence) for sentence in sentences)
        
        segments = []
        current_time = 0.0
        
        for i, sentence in enumerate(sentences):
            # Tính thời gian dựa trên độ dài câu
            sentence_duration = (len(sentence) / total_chars) * total_duration
            
            # Thời gian tối thiểu và tối đa cho một câu
            min_duration = 1.0
            max_duration = 5.0
            sentence_duration = max(min_duration, min(sentence_duration, max_duration))
            
            # Thời gian bắt đầu và kết thúc
            start_time = current_time
            end_time = min(current_time + sentence_duration, total_duration)
            
            segments.append({
                "index": i + 1,
                "start_time": start_time,
                "end_time": end_time,
                "text": sentence.strip(),
                "duration": end_time - start_time
            })
            
            current_time = end_time
            
            # Nếu đã hết thời gian, dừng lại
            if current_time >= total_duration:
                break
        
        return segments

    def _format_time_srt(self, seconds: float) -> str:
        """Format thời gian cho SRT (HH:MM:SS,mmm)"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millisecs = int((seconds % 1) * 1000)
        
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millisecs:03d}"

    def _format_time_vtt(self, seconds: float) -> str:
        """Format thời gian cho VTT (HH:MM:SS.mmm)"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millisecs = int((seconds % 1) * 1000)
        
        return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millisecs:03d}"

    def _generate_srt_content(self, segments: List[Dict[str, Any]]) -> str:
        """Tạo nội dung file SRT"""
        content = []
        
        for segment in segments:
            content.append(str(segment["index"]))
            content.append(
                f"{self._format_time_srt(segment['start_time'])} --> "
                f"{self._format_time_srt(segment['end_time'])}"
            )
            content.append(segment["text"])
            content.append("")  # Dòng trống giữa các subtitle
        
        return "\n".join(content)

    def _generate_vtt_content(self, segments: List[Dict[str, Any]], language: str) -> str:
        """Tạo nội dung file VTT"""
        content = ["WEBVTT"]
        content.append("")  # Dòng trống
        
        # Thêm metadata
        content.append("NOTE")
        content.append(f"Language: {language}")
        content.append(f"Segments: {len(segments)}")
        content.append("")  # Dòng trống
        
        for segment in segments:
            content.append(
                f"{self._format_time_vtt(segment['start_time'])} --> "
                f"{self._format_time_vtt(segment['end_time'])}"
            )
            content.append(segment["text"])
            content.append("")  # Dòng trống giữa các subtitle
        
        return "\n".join(content)

    def generate_subtitles_from_audio_segments(
        self,
        audio_segments: List[Dict[str, Any]],
        text_segments: List[str],
        format: str = "srt"
    ) -> Dict[str, Any]:
        """
        Tạo phụ đề từ các đoạn audio đã chia sẵn
        """
        try:
            if len(audio_segments) != len(text_segments):
                raise ValueError("Số lượng đoạn audio và text không khớp")
            
            segments = []
            for i, (audio_seg, text_seg) in enumerate(zip(audio_segments, text_segments)):
                segments.append({
                    "index": i + 1,
                    "start_time": audio_seg.get("start_time", 0),
                    "end_time": audio_seg.get("end_time", 0),
                    "text": text_seg.strip(),
                    "duration": audio_seg.get("end_time", 0) - audio_seg.get("start_time", 0)
                })
            
            # Tạo file phụ đề
            if format.lower() == "srt":
                content = self._generate_srt_content(segments)
                file_extension = "srt"
            elif format.lower() == "vtt":
                content = self._generate_vtt_content(segments, "vi")
                file_extension = "vtt"
            else:
                raise ValueError(f"Unsupported subtitle format: {format}")
            
            # Lưu file
            import uuid
            file_id = str(uuid.uuid4())
            file_path = self.output_dir / f"{file_id}.{file_extension}"
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return {
                "url": f"/static/subtitles/{file_id}.{file_extension}",
                "file_path": str(file_path),
                "format": format,
                "segments_count": len(segments),
                "file_size": file_path.stat().st_size
            }
            
        except Exception as e:
            logger.error(f"Error generating subtitles from segments: {e}")
            raise

    def get_supported_formats(self) -> List[str]:
        """Lấy danh sách định dạng phụ đề hỗ trợ"""
        return ["srt", "vtt"]

    def get_supported_languages(self) -> List[str]:
        """Lấy danh sách ngôn ngữ hỗ trợ"""
        return ["vi", "en", "ja", "zh", "ko", "fr", "es", "de", "ru"]

# Global instance
subtitle_service = SubtitleService()
