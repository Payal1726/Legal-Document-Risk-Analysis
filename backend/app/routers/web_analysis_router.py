import uuid
from fastapi import APIRouter, HTTPException
from datetime import datetime, timezone
from app.models.document import WebpageAnalyzeInput, DocumentMetadata
from app.models.analysis import AnalysisResult
from app.services.nlp_engine import NLPDocumentEngine
from app.services.storage_service import StorageService

router = APIRouter(prefix="/api/web", tags=["Web & Extension Analysis"])


@router.post("/analyze", response_model=AnalysisResult)
async def analyze_web_policy(input_data: WebpageAnalyzeInput):
    """
    Dedicated endpoint for the Chrome Browser Extension.
    Reuses the exact same shared NLPDocumentEngine as the web app.
    """
    target_text = (
        input_data.selected_text
        if (input_data.selected_text and len(input_data.selected_text.strip()) >= 20)
        else input_data.page_text
    )

    if not target_text or len(target_text.strip()) < 15:
        raise HTTPException(
            status_code=400,
            detail="The webpage text is too short or empty to perform legal risk analysis.",
        )

    doc_id = str(uuid.uuid4())
    doc_title = input_data.title or (input_data.url or "Web Terms of Service")

    metadata = DocumentMetadata(
        id=doc_id,
        filename=doc_title[:100],
        file_type="web",
        file_size_bytes=len(target_text.encode("utf-8")),
        uploaded_at=datetime.now(timezone.utc),
        word_count=len(target_text.split()),
        char_count=len(target_text),
        source="browser_extension",
    )
    await StorageService.save_document(metadata)

    analysis = await NLPDocumentEngine.analyze_document(
        text=target_text,
        filename=doc_title[:100],
        document_id=doc_id,
        source="browser_extension",
        url=input_data.url,
        file_type="web",
        extraction_method="direct_text",
        page_count=1,
    )

    await StorageService.save_analysis(analysis)
    return analysis
