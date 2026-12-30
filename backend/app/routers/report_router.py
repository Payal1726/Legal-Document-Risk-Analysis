from fastapi import APIRouter, HTTPException, Response
from app.services.storage_service import StorageService
from app.services.report_generator import PDFReportGenerator
from app.models.analysis import AnalysisResult

router = APIRouter(prefix="/api/reports", tags=["Reports"])

@router.get("/{analysis_id}/pdf")
async def download_pdf_report(analysis_id: str):
    """
    Generates and downloads a formatted PDF risk evaluation report
    for the specified analysis ID.
    """
    analysis_data = await StorageService.get_analysis(analysis_id)
    if not analysis_data:
        raise HTTPException(status_code=404, detail="Analysis record not found.")

    try:
        analysis_obj = AnalysisResult(**analysis_data)
        pdf_bytes = PDFReportGenerator.generate_pdf(analysis_obj)
        
        safe_filename = "".join(c for c in analysis_obj.filename if c.isalnum() or c in (' ', '_', '-')).rstrip()
        safe_filename = safe_filename.replace(" ", "_")[:30] or "Legal_Risk_Report"
        download_name = f"{safe_filename}_Risk_Report.pdf"

        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="{download_name}"',
                "Content-Type": "application/pdf"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate PDF report: {str(e)}")

