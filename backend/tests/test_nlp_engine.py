import pytest
from app.services.nlp_engine.clause_segmenter import ClauseSegmenter
from app.services.nlp_engine.clause_classifier import ClauseClassifier
from app.services.nlp_engine.risk_detector import RiskDetector
from app.services.nlp_engine.simplifier import PlainEnglishSimplifier
from app.services.nlp_engine.recommender import RecommendationEngine
from app.services.nlp_engine import NLPDocumentEngine

SAMPLE_EMPLOYMENT_AGREEMENT = """
SECTION 1. NON-COMPETE COVENANT
For a period of 3 years following termination of employment, Employee shall not engage in any competing business worldwide directly or indirectly.

SECTION 2. TERMINATION
Employer reserves the right to terminate this agreement immediately without prior notice and without cause or severance pay.

SECTION 3. INTELLECTUAL PROPERTY
Employee hereby assigns all inventions, designs, and patents created on personal time or using personal equipment to the Employer.

SECTION 4. INDEMNIFICATION
Employee agrees to indemnify and hold harmless the Company from any and all third-party claims, liabilities, and damages including attorney fees.

SECTION 5. GOVERNING LAW AND NOTICES
This Agreement shall be construed in accordance with the laws of the State of California. Any notices shall be in writing with 30 days notice.
"""

PREDATORY_INDIAN_EMPLOYMENT = """
This Employment Agreement is entered into between ABC Technologies Pvt. Ltd. and the Employee.
1. Employment Period: The employee agrees to work with the company for a minimum period of three years from the date of joining.
2. Employment Bond: If the employee resigns before completing three years, the employee shall pay the company a penalty of INR 5,00,000, irrespective of reason.
3. Salary Deduction: The company reserves the right to deduct any amount from the employee's salary without prior notification if the management believes loss occurred.
4. Termination: The company reserves the unrestricted right to terminate the employee at any time without providing prior notice, explanation, or severance.
5. Non-Compete: After leaving the company, the employee shall not work for, establish, or provide services to any competing organization anywhere for two years.
6. Intellectual Property: All inventions, software, ideas, research, and creative work developed by the employee during employment or outside working hours belong to the company.
7. Confidentiality: The employee shall not disclose any information related to the company indefinitely, including information that has become public knowledge.
8. Liability: The employee shall be personally responsible for all direct, indirect, incidental, and consequential losses suffered by the company.
9. Policy Modification: The company may modify any employment condition, salary structure, benefits, or responsibilities at any time without prior notice.
10. Final Settlement: The company may withhold the employee's final salary and other payments until management determines that all obligations are cleared.
"""

PREDATORY_WEBSITE_TOS = """
Welcome to XYZ Online Services. By accessing our website, you agree to the following terms.
1. Users agree that all payments made through the website are strictly non-refundable under all circumstances.
2. The company reserves the right to modify these terms and conditions at any time without notifying users.
3. The company shall not be responsible for any financial loss, data loss, service interruption, or damages arising from the use of its platform.
4. Users grant the company permanent, worldwide, irrevocable, royalty-free rights to use, modify, distribute, and sell all content uploaded by users.
5. The company may suspend or terminate user accounts without providing any reason or prior notification.
6. Users agree to indemnify the company against all claims, damages, legal expenses, and financial losses, regardless of whether such losses were caused by the user.
7. The company may automatically renew subscriptions without obtaining additional confirmation from users.
8. Users authorize the company to share their personal information with any third party for commercial purposes without further consent.
9. The company may retain personal information indefinitely, even after account deletion.
10. Any dispute shall be resolved exclusively through arbitration at a location selected by the company.
"""


def test_segmenter_handles_inline_numbered_clauses():
    segments = ClauseSegmenter.segment(PREDATORY_INDIAN_EMPLOYMENT)
    assert len(segments) >= 10
    assert any("Employment Bond" in s["title"] for s in segments)


def test_segmenter_tracks_page_markers():
    text = "[[PAGE_1]]\n1. Position: Employee is hired.\n[[PAGE_2]]\n2. Non-Compete: Cannot work for competing business for 3 years worldwide."
    segments, mode = ClauseSegmenter.segment_with_meta(text)
    assert mode == "structured"
    assert segments[0]["page_number"] == 1
    assert segments[1]["page_number"] == 2
    assert "[[PAGE_" not in segments[1]["text"]


def test_classifier():
    cat1, conf1 = ClauseClassifier.classify("NON-COMPETE COVENANT", "Employee shall not engage in competing business worldwide.")
    assert cat1 == "Non-Compete"
    assert conf1 > 0.5

    cat2, _ = ClauseClassifier.classify("2. Employment Bond", "If employee resigns before completing three years, pay penalty of INR 5,00,000.")
    assert cat2 == "Employment Bond & Lock-in"

    cat3, _ = ClauseClassifier.classify("Clause 1", "All payments are strictly non-refundable under all circumstances.")
    assert cat3 == "Payments, Refunds & Auto-Renewal"


def test_risk_detector_high_risk():
    level, weight, score, flag_type, evidence, reasons, flags = RiskDetector.evaluate(
        "Non-Compete",
        "NON-COMPETE COVENANT",
        "For a period of 3 years following termination, Employee shall not engage in any competing business worldwide."
    )
    assert level == "High"
    assert weight == 1.0
    assert flag_type == "red"
    assert score >= 68.0
    assert evidence is not None and len(evidence) > 10
    assert len(reasons) > 0


def test_documented_risk_formula_and_zero_guard():
    # Exact example from project spec: 3 No Risk, 2 Low, 3 Medium, 2 High => round(467/10) = 47
    score, wsum, level = NLPDocumentEngine._compute_risk_score(3, 2, 3, 2)
    assert wsum == pytest.approx(4.67, abs=0.01)
    assert score == 47.0
    assert level == "Medium"

    # Zero-clause division-by-zero protection
    z_score, z_sum, z_level = NLPDocumentEngine._compute_risk_score(0, 0, 0, 0)
    assert z_score == 0.0
    assert z_sum == 0.0
    assert z_level == "No Risk"


def test_plain_english_simplifier():
    summary = PlainEnglishSimplifier.simplify(
        "Non-Compete",
        "High",
        "For a period of 3 years following termination, Employee shall not engage in any competing business worldwide.",
        ["Excessive non-compete duration"]
    )
    assert any(w in summary.lower() for w in ["anywhere", "world", "restrict", "limit"])


def test_recommender():
    recs = RecommendationEngine.recommend(
        "Non-Compete",
        "High",
        "For a period of 3 years following termination, Employee shall not engage in any competing business worldwide.",
        ["Excessive non-compete duration"]
    )
    assert len(recs) > 0
    assert any("6 months" in r or "radius" in r or "geography" in r for r in recs)


@pytest.mark.asyncio
async def test_full_nlp_pipeline_predatory_employment():
    result = await NLPDocumentEngine.analyze_document(
        PREDATORY_INDIAN_EMPLOYMENT,
        filename="Employment_Agreement.txt"
    )
    assert result.overall_risk_level == "High"
    assert result.overall_risk_score >= 70.0
    assert result.high_risk_count >= 7
    assert result.trust_score >= 70.0
    assert result.red_flag_count >= 8
    assert result.formula_breakdown.total_clauses == result.total_clauses


@pytest.mark.asyncio
async def test_full_nlp_pipeline_predatory_tos():
    result = await NLPDocumentEngine.analyze_document(
        PREDATORY_WEBSITE_TOS,
        filename="Website_Terms.txt"
    )
    assert result.overall_risk_level == "High"
    assert result.overall_risk_score >= 65.0
    assert result.high_risk_count >= 6
    assert result.trust_score >= 70.0


@pytest.mark.asyncio
async def test_full_nlp_pipeline_sample_contract():
    result = await NLPDocumentEngine.analyze_document(
        SAMPLE_EMPLOYMENT_AGREEMENT,
        filename="Sample_Employment_Contract.txt"
    )
    assert result.overall_risk_level == "High"
    assert result.high_risk_count >= 3
    assert len(result.clauses) >= 5
    assert len(result.key_findings) > 0
