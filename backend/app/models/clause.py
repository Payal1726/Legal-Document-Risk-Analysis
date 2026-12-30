from pydantic import BaseModel, Field
from typing import List, Optional

class Clause(BaseModel):
    id: str = Field(description="Unique clause identifier")
    section_number: Optional[str] = Field(default=None, description="Section or paragraph number")
    clause_number: int = Field(default=1, description="Sequential clause index")
    page_number: Optional[int] = Field(default=None, description="Source page number when available")
    location: str = Field(default="Clause 1", description="Human-readable location e.g. 'Page 2, Clause 5'")
    title: str = Field(default="Standard Clause", description="Detected clause title or heading")
    original_text: str = Field(description="Raw text of the clause as extracted")
    clause_category: str = Field(description="Category (e.g., Non-Compete, Termination, IP, Indemnity)")
    classification_confidence: float = Field(default=0.7, ge=0.0, le=1.0, description="Category classification confidence")
    risk_level: str = Field(description="Risk level: No Risk, Low, Medium, or High")
    risk_weight: float = Field(default=0.0, ge=0.0, le=1.0, description="Formula weight: 0, 0.33, 0.67, or 1.0")
    risk_score: float = Field(ge=0.0, le=100.0, description="Clause-level risk score from 0 to 100")
    flag_type: str = Field(default="green", description="'red' for Medium/High risk flags, 'green' for No Risk/Low")
    evidence_excerpt: Optional[str] = Field(default=None, description="Verbatim phrase/sentence triggering the flag")
    risk_reasons: List[str] = Field(default_factory=list, description="Specific identified risk triggers")
    plain_english: str = Field(description="Simple, layman-friendly explanation of the clause")
    legal_caveat: str = Field(
        default="Preliminary automated risk indicator only; enforceability depends on applicable jurisdiction and legal counsel review.",
        description="Scope disclaimer"
    )
    recommendations: List[str] = Field(default_factory=list, description="Actionable advice for the user")
    detected_flags: List[str] = Field(default_factory=list, description="Keywords or legal red-flags identified")
    counter_proposal: Optional[str] = Field(default=None, description="Balanced, professional alternative clause for negotiation")
