import io
import pytest
from app.services.document_parser import DocumentParser

def test_extract_text_from_txt():
    content = "SECTION 1. CONFIDENTIALITY\nThe Employee shall maintain strict secrecy.".encode('utf-8')
    text, ftype = DocumentParser.parse_file(content, "agreement.txt")
    assert ftype == "txt"
    assert "SECTION 1. CONFIDENTIALITY" in text
    assert "Employee shall maintain strict secrecy." in text

def test_clean_text_normalization():
    raw = "Line 1\r\n\r\n\r\n\r\nLine 2    with   extra   spaces."
    cleaned = DocumentParser.clean_text(raw)
    assert "\r" not in cleaned
    assert "    " not in cleaned
    assert "Line 1\n\nLine 2 with extra spaces." == cleaned

def test_extract_docx():
    import docx
    doc = docx.Document()
    doc.add_heading("NON-COMPETE AGREEMENT", 0)
    doc.add_paragraph("Employee agrees not to compete for a period of 2 years.")
    buf = io.BytesIO()
    doc.save(buf)
    docx_bytes = buf.getvalue()
    
    text, ftype = DocumentParser.parse_file(docx_bytes, "contract.docx")
    assert ftype == "docx"
    assert "NON-COMPETE AGREEMENT" in text
    assert "period of 2 years" in text

def test_empty_document_rejection():
    with pytest.raises(ValueError, match="empty or contains no extractable text"):
        DocumentParser.parse_file(b"   \n  \t  ", "empty.txt")

