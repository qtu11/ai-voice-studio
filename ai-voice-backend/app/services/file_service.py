"""
AI Voice Studio - File Processing Service
Xử lý trích xuất văn bản từ các định dạng file khác nhau
"""
import os
import tempfile
from pathlib import Path
from typing import Optional, Dict, Any
import logging

# File processing imports
import fitz  # PyMuPDF
from docx import Document
import pandas as pd
import io

logger = logging.getLogger(__name__)

class FileService:
    def __init__(self):
        self.supported_formats = {
            '.txt': self._extract_txt,
            '.pdf': self._extract_pdf,
            '.docx': self._extract_docx,
            '.csv': self._extract_csv,
            '.xlsx': self._extract_excel,
        }
        
        # Tăng giới hạn lên 2GB để hỗ trợ file lớn
        self.max_file_size = 2 * 1024 * 1024 * 1024  # 2GB

    async def extract_text_from_file(self, file_content: bytes, filename: str) -> Dict[str, Any]:
        """
        Trích xuất văn bản từ file upload
        """
        try:
            file_ext = Path(filename).suffix.lower()
            
            if file_ext not in self.supported_formats:
                raise ValueError(f"Định dạng file không hỗ trợ: {file_ext}")
            
            if len(file_content) > self.max_file_size:
                raise ValueError("File quá lớn (tối đa 10MB)")
            
            logger.info(f"Extracting text from {filename} ({len(file_content)} bytes)")
            
            # Trích xuất văn bản
            text = self.supported_formats[file_ext](file_content)
            
            # Làm sạch văn bản
            cleaned_text = self._clean_text(text)
            
            return {
                "text": cleaned_text,
                "original_filename": filename,
                "file_size": len(file_content),
                "text_length": len(cleaned_text),
                "extracted_at": "2024-01-01T00:00:00Z"  # Mock timestamp
            }
            
        except Exception as e:
            logger.error(f"Error extracting text from {filename}: {e}")
            raise

    def _extract_txt(self, file_content: bytes) -> str:
        """Trích xuất từ file TXT"""
        try:
            # Thử các encoding khác nhau
            encodings = ['utf-8', 'utf-16', 'cp1252', 'latin-1']
            
            for encoding in encodings:
                try:
                    return file_content.decode(encoding)
                except UnicodeDecodeError:
                    continue
            
            # Fallback: decode với errors='replace'
            return file_content.decode('utf-8', errors='replace')
            
        except Exception as e:
            logger.error(f"Error extracting TXT: {e}")
            return "Lỗi đọc file TXT"

    def _extract_pdf(self, file_content: bytes) -> str:
        """Trích xuất từ file PDF"""
        try:
            # Tạo temporary file
            with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as temp_file:
                temp_file.write(file_content)
                temp_file_path = temp_file.name
            
            try:
                # Mở PDF với PyMuPDF
                doc = fitz.open(temp_file_path)
                text = ""
                
                for page_num in range(doc.page_count):
                    page = doc.load_page(page_num)
                    text += page.get_text() + "\n"
                
                doc.close()
                return text.strip()
                
            finally:
                # Xóa temporary file
                os.unlink(temp_file_path)
                
        except Exception as e:
            logger.error(f"Error extracting PDF: {e}")
            return "Lỗi đọc file PDF"

    def _extract_docx(self, file_content: bytes) -> str:
        """Trích xuất từ file DOCX"""
        try:
            # Tạo stream từ bytes
            doc_stream = io.BytesIO(file_content)
            doc = Document(doc_stream)
            
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            
            # Trích xuất text từ tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        text += cell.text + " "
                    text += "\n"
            
            return text.strip()
            
        except Exception as e:
            logger.error(f"Error extracting DOCX: {e}")
            return "Lỗi đọc file DOCX"

    def _extract_csv(self, file_content: bytes) -> str:
        """Trích xuất từ file CSV"""
        try:
            # Thử các encoding khác nhau
            encodings = ['utf-8', 'utf-16', 'cp1252', 'latin-1']
            
            for encoding in encodings:
                try:
                    csv_string = file_content.decode(encoding)
                    # Đọc CSV với pandas
                    df = pd.read_csv(io.StringIO(csv_string))
                    
                    # Chuyển DataFrame thành text
                    text = ""
                    for _, row in df.iterrows():
                        text += " ".join(str(cell) for cell in row if pd.notna(cell)) + "\n"
                    
                    return text.strip()
                    
                except UnicodeDecodeError:
                    continue
                except Exception:
                    continue
            
            return "Lỗi đọc file CSV"
            
        except Exception as e:
            logger.error(f"Error extracting CSV: {e}")
            return "Lỗi đọc file CSV"

    def _extract_excel(self, file_content: bytes) -> str:
        """Trích xuất từ file Excel (XLSX)"""
        try:
            # Tạo stream từ bytes
            excel_stream = io.BytesIO(file_content)
            
            # Đọc tất cả sheets
            df_dict = pd.read_excel(excel_stream, sheet_name=None)
            
            text = ""
            for sheet_name, df in df_dict.items():
                text += f"[Sheet: {sheet_name}]\n"
                for _, row in df.iterrows():
                    text += " ".join(str(cell) for cell in row if pd.notna(cell)) + "\n"
                text += "\n"
            
            return text.strip()
            
        except Exception as e:
            logger.error(f"Error extracting Excel: {e}")
            return "Lỗi đọc file Excel"

    def _clean_text(self, text: str) -> str:
        """Làm sạch văn bản"""
        if not text:
            return ""
        
        # Loại bỏ các ký tự đặc biệt không cần thiết
        import re
        
        # Loại bỏ multiple spaces
        text = re.sub(r'\s+', ' ', text)
        
        # Loại bỏ multiple newlines
        text = re.sub(r'\n+', '\n', text)
        
        # Loại bỏ các ký tự control
        text = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', text)
        
        # Trim
        text = text.strip()
        
        return text

    def get_supported_formats(self) -> Dict[str, str]:
        """Lấy danh sách định dạng hỗ trợ"""
        return {
            '.txt': 'Text File',
            '.pdf': 'PDF Document',
            '.docx': 'Word Document',
            '.csv': 'CSV Spreadsheet',
            '.xlsx': 'Excel Spreadsheet',
        }

    def validate_file(self, filename: str, file_size: int) -> bool:
        """Kiểm tra file có hợp lệ không"""
        file_ext = Path(filename).suffix.lower()
        
        if file_ext not in self.supported_formats:
            return False
        
        if file_size > self.max_file_size:
            return False
        
        return True

# Global instance
file_service = FileService()
