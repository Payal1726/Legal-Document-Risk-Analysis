import io
import re
import shutil
import logging
from typing import Tuple, Dict, Any

logger = logging.getLogger("legal_risk.parser")

MAX_FILE_SIZE_BYTES = 20 * 1024 * 1024  # 20 MB
SUPPORTED_EXTENSIONS = {"pdf", "docx", "doc", "txt", "text", "md"}

# Inline marker inserted between PDF pages so ClauseSegmenter can track exact page numbers.
PAGE_MARKER_FMT = "[[PAGE_{num}]]"
PAGE_MARKER_RE = re.compile(r"\[\[PAGE_(\d+)\]\]")


class DocumentParser:
    @staticmethod
    def is_ocr_available() -> bool:
        """Check whether Tesseract OCR binary and Python wrappers are installed."""
        if not shutil.which("tesseract"):
            return False
        try:
            import pytesseract  # noqa: F401
            import pdf2image  # noqa: F401
            return True
        except Exception:
            return False

    @staticmethod
    def _try_ocr_pdf(file_bytes: bytes) -> Tuple[str, int]:
        """Attempt OCR extraction on a scanned/image PDF using Tesseract."""
        import pytesseract
        from pdf2image import convert_from_bytes

        images = convert_from_bytes(file_bytes, dpi=200)
        parts = []
        for idx, img in enumerate(images, 1):
            ocr_text = pytesseract.image_to_string(img) or ""
            if ocr_text.strip():
                parts.append(f"{PAGE_MARKER_FMT.format(num=idx)}\n{ocr_text.strip()}")
        return DocumentParser.clean_text("\n\n".join(parts)), len(images)

    @staticmethod
    def extract_text_from_pdf(file_bytes: bytes) -> Tuple[str, int, str]:
        """
        Extract text from PDF page-by-page using pypdf, inserting page markers.
        Falls back to Tesseract OCR for scanned PDFs when available.
        Returns (text_with_page_markers, page_count, extraction_method).
        """
        import pypdf
        text_parts = []
        page_count = 0
        try:
            reader = pypdf.PdfReader(io.BytesIO(file_bytes))
            if getattr(reader, "is_encrypted", False):
                try:
                    reader.decrypt("")
                except Exception:
                    raise ValueError("PDF is password-protected and cannot be read. Please upload an unlocked PDF.")
            page_count = len(reader.pages)
            for page_num, page in enumerate(reader.pages, 1):
                page_text = (page.extract_text() or "").strip()
                if page_text:
                    text_parts.append(f"{PAGE_MARKER_FMT.format(num=page_num)}\n{page_text}")
        except ValueError:
            raise
        except Exception as e:
            logger.error(f"Error parsing PDF: {e}")
            raise ValueError(f"Failed to parse PDF document (file may be corrupted): {str(e)}")

        combined = DocumentParser.clean_text("\n\n".join(text_parts))
        non_marker_text = PAGE_MARKER_RE.sub("", combined).strip()

        # If virtually no selectable text was extracted, treat as scanned PDF.
        if len(non_marker_text) < 30:
            if DocumentParser.is_ocr_available():
                try:
                    ocr_text, ocr_pages = DocumentParser._try_ocr_pdf(file_bytes)
                    if len(PAGE_MARKER_RE.sub("", ocr_text).strip()) >= 20:
                        return ocr_text, max(ocr_pages, page_count, 1), "tesseract_ocr"
                except Exception as e:
                    logger.warning(f"OCR fallback failed: {e}")
                    raise ValueError(
                        "This PDF appears to be scanned/image-based and Tesseract OCR failed to extract text. "
                        "Please upload a clearer scan or a text-based PDF/DOCX/TXT."
                    )
            raise ValueError(
                "This PDF appears to be scanned or image-based (no selectable text found). "
                "Install Tesseract OCR (tesseract-ocr, pytesseract, pdf2image) to process scanned PDFs, "
                "or upload a text-based PDF, DOCX, or TXT file."
            )

        return combined, max(page_count, 1), "pypdf"

    @staticmethod
    def extract_text_from_docx(file_bytes: bytes) -> Tuple[str, int, str]:
        """Extract text from DOCX including paragraphs and tables."""
        import docx
        text_parts = []
        try:
            doc = docx.Document(io.BytesIO(file_bytes))
            for para in doc.paragraphs:
                cleaned = para.text.strip()
                if cleaned:
                    text_parts.append(cleaned)

            for table in doc.tables:
                for row in table.rows:
                    row_text = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                    if row_text:
                        text_parts.append(" | ".join(row_text))
        except Exception as e:
            logger.error(f"Error parsing DOCX: {e}")
            raise ValueError(f"Failed to parse DOCX document (file may be corrupted): {str(e)}")

        full_text = DocumentParser.clean_text("\n\n".join(text_parts))
        est_pages = max(1, (len(full_text.split()) // 350) + 1)
        return full_text, est_pages, "python-docx"

    @staticmethod
    def extract_text_from_txt(file_bytes: bytes) -> Tuple[str, int, str]:
        """Extract text from TXT with multiple encoding fallbacks."""
        for encoding in ["utf-8", "utf-8-sig", "latin-1", "cp1252"]:
            try:
                decoded = file_bytes.decode(encoding)
                cleaned = DocumentParser.clean_text(decoded)
                est_pages = max(1, (len(cleaned.split()) // 350) + 1)
                return cleaned, est_pages, "direct_text"
            except UnicodeDecodeError:
                continue
        raise ValueError("Could not decode TXT file with standard encodings (UTF-8, Latin-1, CP1252).")

    @staticmethod
    def strip_page_markers(text: str) -> str:
        """Remove internal [[PAGE_N]] markers before returning text to UI."""
        if not text:
            return ""
        cleaned = PAGE_MARKER_RE.sub("", text)
        return DocumentParser.clean_text(cleaned)

    @staticmethod
    def clean_text(raw_text: str) -> str:
        """Normalize line breaks, repair broken hyphenation, and collapse whitespace."""
        if not raw_text:
            return ""
        text = raw_text.replace("\r\n", "\n").replace("\r", "\n")
        # Normalize non-breaking spaces and smart quotes for consistent NLP matching
        text = text.replace("\u00a0", " ").replace("\u2018", "'").replace("\u2019", "'")
        text = text.replace("\u201c", '"').replace("\u201d", '"')
        # Rejoin words hyphenated across PDF line breaks (e.g. "termi-\nnation")
        text = re.sub(r"([A-Za-z])-\n([A-Za-z])", r"\1\2", text)
        # Collapse 3+ newlines to 2
        text = re.sub(r"\n{3,}", "\n\n", text)
        # Collapse multiple horizontal spaces
        text = re.sub(r"[ \t]+", " ", text)
        return text.strip()

    @classmethod
    def parse_file_with_metadata(cls, file_bytes: bytes, filename: str) -> Dict[str, Any]:
        """Validate file and extract text alongside page count & extraction method."""
        if not file_bytes or len(file_bytes) == 0:
            raise ValueError("Uploaded file is empty (0 bytes).")
        if len(file_bytes) > MAX_FILE_SIZE_BYTES:
            raise ValueError("File exceeds maximum allowed size of 20 MB.")

        ext = filename.lower().split(".")[-1] if "." in filename else ""
        if ext not in SUPPORTED_EXTENSIONS:
            raise ValueError(f"Unsupported file format: '.{ext or 'unknown'}'. Supported formats: PDF, DOCX, TXT.")

        if ext == "pdf":
            text, page_count, method = cls.extract_text_from_pdf(file_bytes)
            file_type = "pdf"
        elif ext in {"docx", "doc"}:
            text, page_count, method = cls.extract_text_from_docx(file_bytes)
            file_type = "docx"
        else:
            text, page_count, method = cls.extract_text_from_txt(file_bytes)
            file_type = "txt"

        if not cls.strip_page_markers(text).strip():
            raise ValueError("Document appears to be empty or contains no extractable text.")

        return {
            "text": text,
            "clean_text": cls.strip_page_markers(text),
            "file_type": file_type,
            "page_count": page_count,
            "extraction_method": method,
        }

    @classmethod
    def parse_file(cls, file_bytes: bytes, filename: str) -> Tuple[str, str]:
        """Backward-compatible wrapper returning (clean_extracted_text, detected_type)."""
        result = cls.parse_file_with_metadata(file_bytes, filename)
        return result["clean_text"], result["file_type"]
