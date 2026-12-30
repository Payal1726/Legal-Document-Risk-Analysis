from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, List

from app.models.analysis import AnalysisResult
from app.services.nlp_engine import NLPDocumentEngine
from app.services.storage_service import StorageService
from app.routers.document_router import get_extracted_text, get_document_meta

router = APIRouter(prefix="/api/analysis", tags=["Analysis"])


class AnalysisRequest(BaseModel):
    document_id: Optional[str] = None
    text: Optional[str] = None
    filename: Optional[str] = "Legal Document"
    source: Optional[str] = "document"
    file_type: Optional[str] = None
    extraction_method: Optional[str] = None
    page_count: Optional[int] = None


@router.post("", response_model=AnalysisResult)
async def analyze_document(request: AnalysisRequest):
    """
    Executes the full NLP analysis pipeline:
      - Prefers stored marked text for document_id so PDF page locations are preserved
      - Classifies clauses into 4 risk tiers (No Risk, Low, Medium, High)
      - Computes documented weighted Risk Score + Trust Score
      - Stores results in MongoDB
    """
    stored_text = get_extracted_text(request.document_id) if request.document_id else ""
    meta = get_document_meta(request.document_id) if request.document_id else {}

    # Prefer stored text with [[PAGE_N]] markers when available for accurate page locations
    text_to_analyze = stored_text or request.text

    if not text_to_analyze or len(text_to_analyze.strip()) < 10:
        raise HTTPException(status_code=400, detail="No valid text found to analyze.")

    analysis = await NLPDocumentEngine.analyze_document(
        text=text_to_analyze,
        filename=request.filename or "Legal Document",
        document_id=request.document_id,
        source=request.source or "document",
        file_type=request.file_type or meta.get("file_type", "txt"),
        extraction_method=request.extraction_method or meta.get("extraction_method", "direct_text"),
        page_count=request.page_count or meta.get("page_count", 1),
    )

    await StorageService.save_analysis(analysis)
    return analysis


@router.get("/history/list", response_model=List[dict])
async def get_analysis_history(limit: int = Query(25, ge=1, le=100)):
    """Retrieves recent document risk analyses from MongoDB."""
    return await StorageService.get_history(limit=limit)


@router.get("/{analysis_id}", response_model=AnalysisResult)
async def get_analysis_by_id(analysis_id: str):
    """Fetches a saved analysis report by ID."""
    result = await StorageService.get_analysis(analysis_id)
    if not result:
        raise HTTPException(status_code=404, detail="Analysis record not found.")
    return result
