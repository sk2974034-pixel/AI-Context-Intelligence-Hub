import csv
import io
import mimetypes
import os
from pathlib import Path
from typing import BinaryIO, Optional

from fastapi import UploadFile

from app.engine.text_cleaner import clean_text
from app.core.config import settings

# Global reference for lazy OCR loading
_ocr_reader = None

def _get_ocr_reader():
    global _ocr_reader
    if _ocr_reader is None:
        try:
            import easyocr
            _ocr_reader = easyocr.Reader(['en'])
        except Exception:
            _ocr_reader = False  # Mark as unavailable
    return _ocr_reader

class DocumentParser:
    @staticmethod
    def extract_text(file_stream: BinaryIO, filename: str, content_type: Optional[str] = None) -> str:
        """
        Detects file type and extracts text from the document.
        """
        content = file_stream.read()
        file_stream.seek(0)
        
        if len(content) > settings.max_upload_size_bytes:
            raise ValueError(f"File size exceeds maximum allowed limit of {settings.max_upload_size_mb}MB.")
        
        ext = Path(filename).suffix.lower() if filename else ""
        mime = content_type
        if not mime or mime == "application/octet-stream":
            mime, _ = mimetypes.guess_type(filename or "")
            if not mime:
                try:
                    import filetype
                    kind = filetype.guess(content)
                    mime = kind.mime if kind else "text/plain"
                except Exception:
                    mime = "text/plain"

        # Explicit handling by extension
        if ext in ['.txt', '.md', '.csv']:
            if ext == '.csv':
                raw_text = DocumentParser._parse_csv(content)
            else:
                raw_text = content.decode("utf-8", errors="ignore")
        elif mime == "application/pdf" or ext == ".pdf":
            raw_text = DocumentParser._parse_pdf(content)
        elif mime == "application/vnd.openxmlformats-officedocument.wordprocessingml.document" or ext == ".docx":
            raw_text = DocumentParser._parse_docx(file_stream)
        elif mime and mime.startswith("image/") or ext in [".png", ".jpg", ".jpeg"]:
            raw_text = DocumentParser._parse_image(content)
        else:
            raw_text = content.decode("utf-8", errors="ignore")

        return clean_text(raw_text)

    @staticmethod
    def _parse_pdf(content: bytes) -> str:
        try:
            import fitz  # PyMuPDF
        except ImportError:
            raise RuntimeError("PyMuPDF is not installed. Run: pip install pymupdf")
            
        doc = fitz.open(stream=content, filetype="pdf")
        text_blocks = []
        for page in doc:
            text_blocks.append(page.get_text("text"))
        return "\n\n".join(text_blocks)

    @staticmethod
    def _parse_docx(file_stream: BinaryIO) -> str:
        try:
            import docx
        except ImportError:
            raise RuntimeError("python-docx is not installed. Run: pip install python-docx")
            
        file_stream.seek(0)
        doc = docx.Document(file_stream)
        return "\n".join([para.text for para in doc.paragraphs])
        
    @staticmethod
    def _parse_csv(content: bytes) -> str:
        text = content.decode("utf-8", errors="ignore")
        f = io.StringIO(text)
        reader = csv.reader(f)
        result = []
        for row in reader:
            result.append(" | ".join(row))
        return "\n".join(result)

    @staticmethod
    def _parse_image(content: bytes) -> str:
        reader = _get_ocr_reader()
        if reader:
            try:
                results = reader.readtext(content, detail=0)
                return "\n".join(results)
            except Exception:
                pass
                
        # Fallback to pytesseract if EasyOCR is unavailable or fails
        try:
            from PIL import Image
            import pytesseract
            image = Image.open(io.BytesIO(content))
            return pytesseract.image_to_string(image)
        except Exception:
            return "[OCR text extraction unavailable or failed]"

def parse_file(upload_file: UploadFile) -> str:
    """
    Helper function compatible with file_parser.py signature.
    """
    return DocumentParser.extract_text(
        upload_file.file, 
        upload_file.filename or "", 
        upload_file.content_type
    )
