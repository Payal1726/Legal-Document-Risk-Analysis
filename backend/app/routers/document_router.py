import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException
from datetime import datetime, timezone

from app.models.document import DocumentMetadata, RawTextInput
from app.services.document_parser import DocumentParser
from app.services.storage_service import StorageService

router = APIRouter(prefix="/api/documents", tags=["Documents"])

# Stores internal text (with [[PAGE_N]] markers for accurate page tracking) and extraction metadata
_document_texts = {}
_document_meta = {}


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """
    Accepts PDF, DOCX, or TXT file upload.
    Validates format, size, and integrity; extracts text (with Tesseract OCR fallback when available).
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file submitted.")

    try:
        content = await file.read()
        parsed = DocumentParser.parse_file_with_metadata(content, file.filename)
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error parsing document: {str(e)}")

    doc_id = str(uuid.uuid4())
    clean_text = parsed["clean_text"]
    words = len(clean_text.split())
    chars = len(clean_text)

    metadata = DocumentMetadata(
        id=doc_id,
        filename=file.filename,
        file_type=parsed["file_type"],
        file_size_bytes=len(content),
        uploaded_at=datetime.now(timezone.utc),
        word_count=words,
        char_count=chars,
        source="upload",
    )

    await StorageService.save_document(metadata)
    _document_texts[doc_id] = parsed["text"]  # Keeps [[PAGE_N]] markers for clause location mapping
    _document_meta[doc_id] = {
        "file_type": parsed["file_type"],
        "page_count": parsed["page_count"],
        "extraction_method": parsed["extraction_method"],
    }

    return {
        "status": "success",
        "document_id": doc_id,
        "filename": file.filename,
        "file_type": parsed["file_type"],
        "page_count": parsed["page_count"],
        "extraction_method": parsed["extraction_method"],
        "ocr_used": parsed["extraction_method"] == "tesseract_ocr",
        "word_count": words,
        "char_count": chars,
        "text_preview": clean_text[:300] + ("..." if len(clean_text) > 300 else ""),
        "extracted_text": clean_text,
    }


@router.post("/raw")
async def upload_raw_text(input_data: RawTextInput):
    """Accepts pasted legal text directly."""
    doc_id = str(uuid.uuid4())
    cleaned = DocumentParser.clean_text(input_data.text)
    words = len(cleaned.split())
    chars = len(cleaned)
    est_pages = max(1, (words // 350) + 1)

    metadata = DocumentMetadata(
        id=doc_id,
        filename=input_data.title or "Pasted Document",
        file_type="txt",
        file_size_bytes=len(cleaned.encode("utf-8")),
        uploaded_at=datetime.now(timezone.utc),
        word_count=words,
        char_count=chars,
        source="manual_paste",
    )

    await StorageService.save_document(metadata)
    _document_texts[doc_id] = cleaned
    _document_meta[doc_id] = {
        "file_type": "txt",
        "page_count": est_pages,
        "extraction_method": "direct_text",
    }

    return {
        "status": "success",
        "document_id": doc_id,
        "filename": metadata.filename,
        "file_type": "txt",
        "page_count": est_pages,
        "extraction_method": "direct_text",
        "word_count": words,
        "char_count": chars,
        "extracted_text": cleaned,
    }


def get_extracted_text(doc_id: str) -> str:
    return _document_texts.get(doc_id, "")


def get_document_meta(doc_id: str) -> dict:
    return _document_meta.get(doc_id, {})


def set_extracted_text(doc_id: str, text: str):
    _document_texts[doc_id] = text
