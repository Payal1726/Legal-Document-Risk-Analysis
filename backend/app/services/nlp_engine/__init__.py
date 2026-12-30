import uuid
from typing import List, Dict, Optional
from datetime import datetime, timezone

from app.models.clause import Clause
from app.models.analysis import (
    AnalysisResult,
    RiskDistribution,
    RiskFormulaBreakdown,
    TrustBreakdown,
)
from app.services.document_parser import DocumentParser
from app.services.nlp_engine.clause_segmenter import ClauseSegmenter
from app.services.nlp_engine.clause_classifier import ClauseClassifier
from app.services.nlp_engine.risk_detector import RiskDetector, RISK_WEIGHTS
from app.services.nlp_engine.simplifier import PlainEnglishSimplifier
from app.services.nlp_engine.recommender import RecommendationEngine
from app.services.nlp_engine.llm_enhancer import LLMEnhancer


class NLPDocumentEngine:
    """
    Unified legal & employment document analysis pipeline.

    Stages:
      1. Segmentation (with source page tracking)
      2. Category Classification
      3. 4-tier Risk Detection (No Risk / Low / Medium / High) + Evidence Excerpting
      4. Documented Weighted Risk Score calculation:
         RiskScore = round(100 * (0*P_NC + 0.33*P_L + 0.67*P_M + 1*P_H) / (P_NC + P_L + P_M + P_H))
      5. Transparent Trust Score (analysis confidence) calculation
      6. Plain-English simplification & balanced counter-clause generation
      7. Optional LLM summary enhancement (when configured & enabled)
    """

    @classmethod
    def _compute_risk_score(cls, p_nc: int, p_l: int, p_m: int, p_h: int) -> tuple[float, float, str]:
        total = p_nc + p_l + p_m + p_h
        if total == 0:
            return 0.0, 0.0, "No Risk"
        weighted_sum = round(
            (0.00 * p_nc) + (0.33 * p_l) + (0.67 * p_m) + (1.00 * p_h),
            2,
        )
        score = float(round((100.0 * weighted_sum) / total))

        # Transparent interpretation bands (also elevated if multiple High clauses exist)
        if score >= 65.0 or (p_h >= 3 and (p_h / total) >= 0.25):
            level = "High"
        elif score >= 35.0 or p_h >= 1:
            level = "Medium"
        elif score > 0.0 or p_l > 0:
            level = "Low"
        else:
            level = "No Risk"
        return score, weighted_sum, level

    @classmethod
    def _compute_trust_score(
        cls,
        clauses: List[Clause],
        segmentation_mode: str,
        extraction_method: str,
        word_count: int,
    ) -> tuple[float, TrustBreakdown]:
        # 1. Extraction Quality (30%)
        if extraction_method == "tesseract_ocr":
            extraction_q = 78.0
        elif extraction_method in {"pypdf", "python-docx", "direct_text"}:
            extraction_q = 95.0
        else:
            extraction_q = 85.0
        if word_count < 40:
            extraction_q = max(45.0, extraction_q - 25.0)
        elif word_count < 100:
            extraction_q = max(60.0, extraction_q - 10.0)

        # 2. Segmentation Clarity (20%)
        seg_q = {
            "structured": 95.0,
            "paragraph": 80.0,
            "single": 58.0,
        }.get(segmentation_mode, 70.0)

        # 3. Classification Specificity (25%)
        total = len(clauses)
        if total > 0:
            specific_count = sum(
                1 for c in clauses if c.clause_category != ClauseClassifier.GENERIC_CATEGORY
            )
            class_q = round((specific_count / total) * 100.0, 1)
        else:
            class_q = 0.0

        # 4. Evidence Coverage (25%)
        red_clauses = [c for c in clauses if c.flag_type == "red"]
        if red_clauses:
            with_evidence = sum(1 for c in red_clauses if c.evidence_excerpt and c.detected_flags)
            evid_q = round((with_evidence / len(red_clauses)) * 100.0, 1)
        else:
            evid_q = 90.0 if total > 0 else 0.0

        trust = round(
            (0.30 * extraction_q) + (0.20 * seg_q) + (0.25 * class_q) + (0.25 * evid_q),
            1,
        )
        trust = max(0.0, min(100.0, trust))

        explanation = (
            f"Derived from text extraction quality ({extraction_q:.0f}%), "
            f"clause segmentation clarity ({seg_q:.0f}%, {segmentation_mode} layout), "
            f"category specificity ({class_q:.0f}% mapped to legal domains), "
            f"and verbatim evidence coverage ({evid_q:.0f}%)."
        )
        return trust, TrustBreakdown(
            extraction_quality=round(extraction_q, 1),
            segmentation_clarity=round(seg_q, 1),
            classification_specificity=class_q,
            evidence_coverage=evid_q,
            explanation=explanation,
        )

    @classmethod
    async def analyze_document(
        cls,
        text: str,
        filename: str = "Document",
        document_id: str = None,
        source: str = "document",
        url: str = None,
        file_type: str = "txt",
        extraction_method: str = "direct_text",
        page_count: Optional[int] = None,
    ) -> AnalysisResult:
        if not document_id:
            document_id = str(uuid.uuid4())
        analysis_id = str(uuid.uuid4())

        # Step 1: Segmentation (tracks [[PAGE_N]] markers if present)
        raw_segments, segmentation_mode = ClauseSegmenter.segment_with_meta(text)
        clean_full_text = DocumentParser.strip_page_markers(text)
        if not raw_segments and clean_full_text:
            raw_segments = [{
                "section_number": "1",
                "title": "Document Provisions",
                "text": clean_full_text,
                "page_number": 1 if page_count else None,
            }]

        clauses: List[Clause] = []
        category_counts: Dict[str, int] = {}
        p_nc = p_l = p_m = p_h = 0
        all_red_flag_labels: List[str] = []
        all_green_flag_notes: List[str] = []
        max_page_seen = 1

        # Step 2: Analyze each clause independently
        for idx, seg in enumerate(raw_segments, 1):
            clause_id = f"clause-{idx}"
            title = seg.get("title") or f"Clause {idx}"
            clause_text = seg.get("text") or ""
            section_num = seg.get("section_number")
            page_num = seg.get("page_number")
            if page_num and page_num > max_page_seen:
                max_page_seen = page_num

            location = f"Page {page_num}, Clause {idx}" if page_num else f"Clause {idx}"

            category, confidence = ClauseClassifier.classify(title, clause_text)
            category_counts[category] = category_counts.get(category, 0) + 1

            risk_level, risk_weight, risk_score, flag_type, evidence_excerpt, reasons, flags = (
                RiskDetector.evaluate(category, title, clause_text)
            )

            if risk_level == "High":
                p_h += 1
                all_red_flag_labels.extend(flags)
            elif risk_level == "Medium":
                p_m += 1
                all_red_flag_labels.extend(flags)
            elif risk_level == "Low":
                p_l += 1
                all_green_flag_notes.append(f"{title} ({category}) — minor/standard terms")
            else:
                p_nc += 1
                all_green_flag_notes.append(f"{title} — no risk indicators detected")

            plain_summary = PlainEnglishSimplifier.simplify(category, risk_level, clause_text, reasons)
            recommendations = RecommendationEngine.recommend(category, risk_level, clause_text, reasons)
            counter_proposal = RecommendationEngine.generate_counter_clause(category, risk_level, clause_text)

            clauses.append(
                Clause(
                    id=clause_id,
                    section_number=section_num,
                    clause_number=idx,
                    page_number=page_num,
                    location=location,
                    title=title,
                    original_text=clause_text,
                    clause_category=category,
                    classification_confidence=confidence,
                    risk_level=risk_level,
                    risk_weight=risk_weight,
                    risk_score=risk_score,
                    flag_type=flag_type,
                    evidence_excerpt=evidence_excerpt,
                    risk_reasons=reasons,
                    plain_english=plain_summary,
                    recommendations=recommendations,
                    detected_flags=flags,
                    counter_proposal=counter_proposal,
                )
            )

        # Step 3: Exact Documented Weighted Risk Score Formula
        total_clauses = len(clauses)
        overall_score, weighted_sum, overall_level = cls._compute_risk_score(p_nc, p_l, p_m, p_h)
        formula_breakdown = RiskFormulaBreakdown(
            p_nc=p_nc,
            p_l=p_l,
            p_m=p_m,
            p_h=p_h,
            total_clauses=total_clauses,
            weighted_sum=weighted_sum,
        )

        # Step 4: Transparent Trust Score (Analysis Confidence)
        word_count = len(clean_full_text.split())
        trust_score, trust_breakdown = cls._compute_trust_score(
            clauses=clauses,
            segmentation_mode=segmentation_mode,
            extraction_method=extraction_method,
            word_count=word_count,
        )

        red_flag_count = p_h + p_m
        green_flag_count = p_l + p_nc

        # Step 5: Executive Summary & Evidence-Backed Key Findings
        high_cats = list(dict.fromkeys(c.clause_category for c in clauses if c.risk_level == "High"))
        med_cats = list(dict.fromkeys(c.clause_category for c in clauses if c.risk_level == "Medium"))

        if overall_level == "High":
            summary = (
                f"High risk detected (Risk Score {overall_score:.0f}/100, Trust Score {trust_score:.0f}/100). "
                f"Found {p_h} High-risk and {p_m} Medium-risk clauses across {total_clauses} analyzed clauses, "
                f"notably in {', '.join(high_cats[:4]) if high_cats else 'key restrictive terms'}. "
                "Legal review and redlining are strongly recommended before signing."
            )
        elif overall_level == "Medium":
            focus_cats = (high_cats + med_cats)[:4]
            summary = (
                f"Moderate risk identified (Risk Score {overall_score:.0f}/100, Trust Score {trust_score:.0f}/100). "
                f"Detected {p_h} High-risk and {p_m} Medium-risk clauses requiring review"
                f"{', particularly in ' + ', '.join(focus_cats) if focus_cats else ''}."
            )
        elif overall_level == "Low":
            summary = (
                f"Low risk profile (Risk Score {overall_score:.0f}/100, Trust Score {trust_score:.0f}/100). "
                f"Out of {total_clauses} clauses, {p_nc} showed no risk indicators and {p_l} contain only minor/standard obligations."
            )
        else:
            summary = (
                f"No significant risk indicators found (Risk Score {overall_score:.0f}/100, Trust Score {trust_score:.0f}/100) "
                f"across {total_clauses} analyzed clause(s)."
            )

        findings: List[str] = []
        for c in clauses:
            if c.risk_level == "High" and c.risk_reasons:
                findings.append(f"[{c.location} · {c.clause_category}] {c.risk_reasons[0]}")
        for c in clauses:
            if c.risk_level == "Medium" and c.risk_reasons and len(findings) < 6:
                findings.append(f"[{c.location} · {c.clause_category}] {c.risk_reasons[0]}")
        if not findings:
            findings.append("No High or Medium risk indicators were detected across the analyzed clauses.")

        result_dict = {
            "id": analysis_id,
            "document_id": document_id,
            "filename": filename,
            "source": source,
            "file_type": file_type,
            "extraction_method": extraction_method,
            "page_count": max(page_count or 1, max_page_seen),
            "url": url,
            "analyzed_at": datetime.now(timezone.utc),
            "overall_risk_score": overall_score,
            "overall_risk_level": overall_level,
            "risk_distribution": RiskDistribution(
                no_risk=p_nc,
                low=p_l,
                medium=p_m,
                high=p_h,
            ),
            "formula_breakdown": formula_breakdown,
            "trust_score": trust_score,
            "trust_breakdown": trust_breakdown,
            "total_clauses": total_clauses,
            "no_risk_count": p_nc,
            "low_risk_count": p_l,
            "medium_risk_count": p_m,
            "high_risk_count": p_h,
            "red_flag_count": red_flag_count,
            "green_flag_count": green_flag_count,
            "executive_summary": summary,
            "key_findings": list(dict.fromkeys(findings))[:6],
            "category_distribution": category_counts,
            "top_critical_flags": list(dict.fromkeys(all_red_flag_labels))[:8],
            "green_flags": list(dict.fromkeys(all_green_flag_notes))[:6],
            "clauses": clauses,
        }

        if LLMEnhancer.is_available():
            result_dict = await LLMEnhancer.enhance_analysis(clean_full_text, result_dict)

        return AnalysisResult(**result_dict)
