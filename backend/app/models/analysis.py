from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime, timezone
from app.models.clause import Clause

class RiskDistribution(BaseModel):
    no_risk: int = Field(default=0)
    low: int = Field(default=0)
    medium: int = Field(default=0)
    high: int = Field(default=0)

class TrustBreakdown(BaseModel):
    extraction_quality: float = Field(default=0.0, description="Text readability and extraction method quality (0-100)")
    segmentation_clarity: float = Field(default=0.0, description="How cleanly clauses were identified (0-100)")
    classification_specificity: float = Field(default=0.0, description="Share of clauses mapped to specific legal categories (0-100)")
    evidence_coverage: float = Field(default=0.0, description="Share of flagged clauses backed by verbatim evidence (0-100)")
    explanation: str = Field(default="", description="Plain-language explanation of how Trust Score was derived")

class RiskFormulaBreakdown(BaseModel):
    p_nc: int = Field(default=0, description="Count of No Risk clauses (weight 0)")
    p_l: int = Field(default=0, description="Count of Low Risk clauses (weight 0.33)")
    p_m: int = Field(default=0, description="Count of Medium Risk clauses (weight 0.67)")
    p_h: int = Field(default=0, description="Count of High Risk clauses (weight 1.00)")
    total_clauses: int = Field(default=0)
    weighted_sum: float = Field(default=0.0)
    formula: str = Field(
        default="round(100 * (0*P_NC + 0.33*P_L + 0.67*P_M + 1*P_H) / (P_NC + P_L + P_M + P_H))",
        description="Documented weighted Risk Score formula"
    )

class AnalysisResult(BaseModel):
    id: str = Field(description="Unique analysis record identifier")
    document_id: str = Field(description="Associated document ID")
    filename: str = Field(description="Document filename or webpage title")
    source: str = Field(default="document", description="document, browser_extension, manual_paste")
    file_type: str = Field(default="txt", description="pdf, docx, txt, or web")
    extraction_method: str = Field(default="direct_text", description="pypdf, python-docx, direct_text, tesseract_ocr")
    page_count: int = Field(default=1)
    url: Optional[str] = Field(default=None, description="Source URL if scanned via extension")
    analyzed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    # Risk Metrics (4-tier documented formula)
    overall_risk_score: float = Field(ge=0.0, le=100.0, description="Weighted Risk Score 0-100")
    overall_risk_level: str = Field(description="No Risk, Low, Medium, or High")
    risk_distribution: RiskDistribution = Field(default_factory=RiskDistribution)
    formula_breakdown: RiskFormulaBreakdown = Field(default_factory=RiskFormulaBreakdown)

    # Trust / Confidence Score
    trust_score: float = Field(default=0.0, ge=0.0, le=100.0, description="Analysis confidence score 0-100")
    trust_breakdown: TrustBreakdown = Field(default_factory=TrustBreakdown)

    # Counts (kept flat for backward compatibility + no_risk added)
    total_clauses: int = Field(default=0)
    no_risk_count: int = Field(default=0)
    low_risk_count: int = Field(default=0)
    medium_risk_count: int = Field(default=0)
    high_risk_count: int = Field(default=0)

    # Red / Green flag summary counts
    red_flag_count: int = Field(default=0)
    green_flag_count: int = Field(default=0)

    # Insights
    executive_summary: str = Field(description="High-level evaluation of the document")
    key_findings: List[str] = Field(default_factory=list, description="Top takeaways & warnings")
    category_distribution: Dict[str, int] = Field(default_factory=dict, description="Count per clause category")
    top_critical_flags: List[str] = Field(default_factory=list, description="Immediate red flags detected")
    green_flags: List[str] = Field(default_factory=list, description="Balanced or no-risk clause highlights")
    disclaimer: str = Field(
        default="Preliminary automated risk analysis for informational purposes only — not legally binding advice.",
        description="Legal disclaimer"
    )

    # Clause Breakdown
    clauses: List[Clause] = Field(default_factory=list, description="Full analyzed clause breakdown")
