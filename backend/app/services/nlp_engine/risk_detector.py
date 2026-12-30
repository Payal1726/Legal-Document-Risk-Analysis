import re
from typing import List, Tuple, Optional

# Documented Risk Score weights
RISK_WEIGHTS = {
    "No Risk": 0.00,
    "Low": 0.33,
    "Medium": 0.67,
    "High": 1.00,
}


def _extract_matching_sentence(text: str, span_start: int, span_end: int) -> str:
    """Return the sentence containing the matched span for clear evidence display."""
    if not text:
        return ""
    # Find nearest sentence boundaries
    sent_start = max(
        text.rfind(". ", 0, span_start),
        text.rfind("\n", 0, span_start),
    )
    sent_start = 0 if sent_start == -1 else sent_start + 1
    sent_end_dot = text.find(". ", span_end)
    sent_end_nl = text.find("\n", span_end)
    candidates = [idx for idx in (sent_end_dot, sent_end_nl) if idx != -1]
    sent_end = min(candidates) + 1 if candidates else len(text)
    snippet = text[sent_start:sent_end].strip()
    if len(snippet) > 320:
        snippet = snippet[:317] + "..."
    return snippet


class RiskDetector:
    """
    Evaluates individual legal & employment clauses using transparent, synonym-tolerant
    NLP risk indicator rules, assigning one of 4 documented severity levels:
      - No Risk (weight 0.00, Green Flag)
      - Low     (weight 0.33, Green Flag)
      - Medium  (weight 0.67, Red Flag)
      - High    (weight 1.00, Red Flag)

    Always captures verbatim evidence excerpts so users can verify every warning.
    """

    # Each rule: (regex, weight_points, severity_floor, label, reason)
    # severity_floor ensures critical clauses never get diluted to Low/No Risk.
    RISK_RULES: List[Tuple[str, float, str, str, str]] = [
        # --- Employment Bonds / Lock-in / Penalties ---
        (
            r"(?=.*\b(employment\s+bond|service\s+bond|bond|resign\w*\s+before\s+completing|early\s+resignation|leaving\s+before)\b)"
            r"(?=.*\b(penalty|pay|repay|damages|inr|rs\.?|₹|\$|usd|eur|lakh|00,000|forfeit)\b)",
            78, "High", "Financial Bond / Exit Penalty",
            "Imposes a financial penalty or employment bond for resigning before completing a fixed service period. Enforceability varies significantly by jurisdiction.",
        ),
        (
            r"\bliquidated\s+damages\b|\bpenalty\s+(of|fee|amount)\b",
            72, "High", "Monetary Breach Penalty",
            "Specifies a pre-set monetary penalty or liquidated damages that may be disproportionate to actual losses.",
        ),
        (
            r"\bminimum\s+(service\s+)?period\s+of\s+(2|3|4|5|two|three|four|five)\s+years?\b",
            52, "Medium", "Long Lock-in Period",
            "Locks the employee into a multi-year minimum tenure (2+ years), reducing career flexibility.",
        ),

        # --- Non-Compete ---
        (
            r"(?=.*\b(2|3|4|5|two|three|four|five)\s+years?\b)(?=.*\b(compet\w*|restrict\w*|non-?compete)\b)",
            80, "High", "Extended Non-Compete Duration",
            "Post-employment non-compete exceeds 1 year, severely restricting future job opportunities. Enforceability requires jurisdiction-specific legal review.",
        ),
        (
            r"(?=.*\b(worldwide|global|nationwide|anywhere|unlimited|any\s+location)\b)(?=.*\b(compet\w*|restrict\w*|business|organization|services)\b)",
            76, "High", "Unbounded Non-Compete Geography",
            "Geographic scope is worldwide/anywhere rather than limited to a reasonable local market or specific territory.",
        ),
        (
            r"\bnot\s+(work\s+for|engage\s+in|establish|provide\s+services\s+to)\b.{0,80}\b(competing|similar)\b",
            70, "High", "Broad Employment Restriction",
            "Restricts you from joining or serving competing or similar organizations after leaving.",
        ),
        (
            r"(?=.*\b(6|12|six|twelve)\s+months?\b)(?=.*\b(compet\w*|solicit\w*|restrict\w*)\b)",
            50, "Medium", "6–12 Month Restrictive Covenant",
            "Restrictive covenant lasts 6–12 months; verify exact scope, geographic limits, and consideration.",
        ),

        # --- Termination ---
        (
            r"(?=.*\b(terminat\w*|dismiss\w*|suspend\w*)\b)"
            r"(?=.*\b(without\s+(any\s+)?(providing\s+)?(prior\s+)?(notice|notification|warning|explanation|reason|cause|severance|compensation)|at\s+any\s+time\s+without|immediately\s+without|unrestricted\s+right)\b)",
            80, "High", "Unilateral Termination Without Notice/Cause",
            "Permits abrupt termination or account suspension without advance notice, written explanation, or severance safeguards.",
        ),
        (
            r"\b(immediate(ly)?|instant(ly)?)\b.{0,60}\bterminat\w*\b|\bterminat\w*\b.{0,60}\b(immediate(ly)?|instant(ly)?)\b",
            70, "High", "Immediate Termination Clause",
            "Allows immediate termination with little or no transition period.",
        ),
        (
            r"(?=.*\bnotice\s+period\b)(?=.*\b(less\s+than\s+14\s+days|7\s+days|one\s+week)\b)",
            48, "Medium", "Short Notice Period",
            "Notice period is shorter than standard 14–30 days, leaving limited transition protection.",
        ),
        (
            r"\bterminate\s+at\s+will\b|\bat-?will\s+employment\b",
            48, "Medium", "At-Will Employment",
            "At-will wording allows either side to end employment without cause; verify severance and notice expectations.",
        ),

        # --- Salary Deductions & Final Settlement ---
        (
            r"(?=.*\b(deduct|withhold|forfeit\w*)\b)"
            r"(?=.*\b(salary|wages|final\s+salary|final\s+settlement|pay|compensation|commissions|payments?)\b)"
            r"(?=.*\b(without\s+prior|any\s+amount|management\s+(determines|deems|believes)|at\s+its\s+discretion|until\s+management|sole\s+discretion|irrespective)\b)",
            78, "High", "Arbitrary Salary Deduction / Withholding",
            "Allows unilateral salary deductions or indefinite withholding of final settlement without objective criteria or prior notice.",
        ),
        (
            r"\bclawback\b.{0,60}\b(bonus|signing|relocation)\b|\brepayment\s+of\s+bonus\b",
            52, "Medium", "Bonus Clawback Provision",
            "Requires repaying bonuses or relocation funds if you leave early; confirm whether repayment is pro-rated.",
        ),

        # --- Intellectual Property & User Content License ---
        (
            r"(?=.*\b(inventions?|software|ideas?|research|creative\s+work|code|discoveries|designs?)\b)"
            r"(?=.*\b(personal\s+time|own\s+time|personal\s+equipment|off[- ]hours|outside\s+(working\s+hours|the\s+workplace|office|employment)|regardless\s+of\s+whether)\b)",
            82, "High", "Overbroad IP Assignment (Off-Hours)",
            "Claims ownership over inventions, code, or ideas created outside work hours or on personal equipment.",
        ),
        (
            r"\bassigns?\s+all\s+(past,?\s+present\s+and\s+future\s+)?inventions\b",
            72, "High", "Blanket IP Assignment",
            "Assigns all inventions broadly without excluding pre-existing or unrelated personal work.",
        ),
        (
            r"\bwaives?\s+(all\s+)?moral\s+rights\b",
            62, "Medium", "Moral Rights Waiver",
            "Forfeits attribution and moral rights over created works.",
        ),
        (
            r"(?=.*\b(permanent|perpetual|irrevocable)\b)(?=.*\b(worldwide|royalty-?free|sell|distribute|modify)\b)(?=.*\b(content|uploads?|submissions?|user)\b)",
            78, "High", "Perpetual Irrevocable Content License",
            "Grants the platform permanent, worldwide, royalty-free rights to exploit, distribute, or sell user-uploaded content.",
        ),

        # --- Confidentiality & Data Retention ---
        (
            r"(?=.*\bconfidential\w*|\bdisclose\s+any\s+information\b)"
            r"(?=.*\b(indefinitely|perpetual(ly)?|forever|even\s+(if|after)\b.*public)\b)",
            60, "Medium", "Indefinite Confidentiality Obligation",
            "Imposes an indefinite NDA with no sunset date and potentially covers information already in the public domain.",
        ),
        (
            r"(?=.*\bretain\b.{0,40}\b(personal\s+(data|information)|data)\b)"
            r"(?=.*\b(indefinitely|even\s+after\s+account\s+deletion|permanently|forever)\b)",
            76, "High", "Indefinite Data Retention",
            "Allows storing personal information indefinitely, even after you delete your account.",
        ),
        (
            r"(?=.*\b(share|sell|disclose|transfer)\b.{0,50}\b(personal\s+(data|information)|data)\b)"
            r"(?=.*\b(third[- ]part(y|ies)|commercial\s+purposes|marketing\s+partners|affiliates|without\s+further\s+consent|without\s+consent)\b)",
            74, "High", "Third-Party Data Sharing Without Consent",
            "Authorizes sharing or monetizing personal data with third parties without obtaining explicit consent.",
        ),

        # --- Liability & Indemnification ---
        (
            r"(?=.*\b(employee|contractor|user|customer)\b)"
            r"(?=.*\b(personally\s+(responsible|liable)|solely\s+liable|unlimited\s+liability)\b)"
            r"(?=.*\b(direct|indirect|incidental|consequential|all\s+losses|any\s+loss|damages)\b)",
            84, "High", "Uncapped Personal Liability",
            "Makes the individual personally liable for direct, indirect, or consequential losses with no monetary cap.",
        ),
        (
            r"\b(shall\s+not\s+be\s+(responsible|liable)|no\s+liability\s+whatsoever|disclaim\w*\s+all\s+warranties)\b.{0,120}\b(financial\s+loss|data\s+loss|service\s+interruption|damages|any\s+loss)\b",
            72, "High", "Broad Company Liability Waiver",
            "Disclaims responsibility for financial loss, data loss, outages, or damages arising from using the platform.",
        ),
        (
            r"\bwaives?\s+(any|all)\s+claims?\s+for\s+(gross\s+negligence|willful\s+misconduct)\b",
            88, "High", "Gross Negligence Waiver",
            "Attempts to waive liability even for gross negligence or intentional wrongdoing.",
        ),
        (
            r"(?=.*\bindemnif\w*\b)"
            r"(?=.*\b(all\s+claims|any\s+and\s+all|legal\s+expenses|attorney('?s)?\s+fees|financial\s+losses|regardless\s+of\s+(whether|fault)|third[- ]party\s+claims)\b)",
            78, "High", "Broad One-Sided Indemnification",
            "Requires you to cover the company's legal fees, claims, and losses — potentially even where fault is unclear.",
        ),

        # --- Unilateral Modification ---
        (
            r"(?=.*\b(modify|amend|change|alter|update|replace)\b)"
            r"(?=.*\b(terms|conditions|agreement|policy|employment\s+condition|salary\s+structure|benefits|responsibilities)\b)"
            r"(?=.*\b(at\s+any\s+time|sole\s+discretion|without\s+(prior\s+)?(written\s+)?(notice|notifying|consent))\b)",
            76, "High", "Unilateral Modification Without Notice",
            "Allows the company to change contract terms, policies, or compensation at any time without notice or mutual consent.",
        ),
        (
            r"\bcontinued\s+(use|employment)\s+constitutes\s+(irrevocable\s+)?acceptance\b",
            66, "Medium", "Silent Auto-Acceptance",
            "Treats continued use or employment as automatic agreement to future unilateral changes.",
        ),

        # --- Payments, Refunds & Auto-Renewal ---
        (
            r"\bstrictly\s+non-?refundable\b|\bnon-?refundable\s+under\s+all\s+circumstances\b|\bno\s+refunds?\b",
            62, "Medium", "Strict No-Refund Policy",
            "Eliminates refunds under all circumstances, even if the service fails to deliver as promised.",
        ),
        (
            r"(?=.*\bauto(matically)?[- ]?renew\w*\b)(?=.*\b(without\s+(obtaining\s+)?(additional\s+)?(confirmation|notice|consent))\b)",
            64, "Medium", "Auto-Renewal Without Confirmation",
            "Automatically renews paid subscriptions and charges you without requiring prior confirmation.",
        ),

        # --- Dispute Resolution & Arbitration ---
        (
            r"\bwaive(s|d)?\s+(the\s+|any\s+)?right\s+to\s+(a\s+)?jury\s+trial\b",
            72, "High", "Jury Trial Waiver",
            "Waives your right to a court trial by jury.",
        ),
        (
            r"\bclass\s+action\s+waiver\b|\bwaives?\s+(the\s+)?right\s+to\s+(initiate,?.*?|participate\s+in\s+)(a\s+)?class\s+action\b",
            74, "High", "Class Action Waiver",
            "Prevents joining collective or class-action legal claims.",
        ),
        (
            r"(?=.*\barbitrat\w*\b)(?=.*\b(exclusively|binding|sole\s+remedy|location\s+selected\s+by|at\s+(employee|user)'?s\s+expense)\b)",
            66, "Medium", "Mandatory Company-Selected Arbitration",
            "Forces private arbitration (potentially at a venue chosen by the company) rather than accessible local courts.",
        ),

        # --- Non-Solicitation ---
        (
            r"\bnon-?solicit(ation)?\b|\bsolicit\s+(clients|customers|employees)\b",
            45, "Medium", "Non-Solicitation Restriction",
            "Restricts contacting former clients or recruiting colleagues after separation; review exact scope and duration.",
        ),
        (
            r"\bsole\s+discretion\b",
            42, "Medium", "One-Sided Sole Discretion",
            "Grants one party unchecked discretion to interpret or enforce this obligation.",
        ),
    ]

    # Balanced / protective "Green Flag" patterns indicating fair or low-risk language
    GREEN_FLAG_RULES: List[Tuple[str, str]] = [
        (r"\b(30|45|60)\s+(days|days')?\s+(advance\s+)?written\s+notice\b", "Provides standard 30–60 days advance written notice."),
        (r"\bmutual(ly)?\s+(agree|agreed|consent|indemnif\w*)\b", "Contains balanced, mutual language protecting both parties."),
        (r"\bseverance\s+(pay|package|equal\s+to)\b(?!.*\bno\s+severance|zero\s+severance)", "Includes explicit severance protection."),
        (r"\bpro[- ]rata\b|\bforgiven\s+pro[- ]rata\b", "Uses fair pro-rated terms rather than all-or-nothing penalties."),
        (r"\bopt[- ]?out\b|\bdelete\s+(your\s+)?data\b|\bgdpr\s+compliant\b", "Includes user privacy/opt-out safeguards."),
        (r"\bcure\s+period\b|\bopportunity\s+to\s+cure\b", "Grants a cure period to resolve issues before termination."),
        (r"\bpersonal\s+time\b.{0,40}\b(exempt|excluded|not\s+apply)\b", "Explicitly exempts personal off-hours creations from IP assignment."),
        (r"\b(base\s+salary|monthly\s+salary|annual\s+salary|payable\s+monthly|paid\s+bi-?weekly)\b", "Clearly states compensation/payment terms without punitive language."),
    ]

    SEVERITY_RANK = {"No Risk": 0, "Low": 1, "Medium": 2, "High": 3}

    @classmethod
    def evaluate(cls, category: str, title: str, text: str) -> Tuple[str, float, float, str, Optional[str], List[str], List[str]]:
        """
        Evaluate a single clause.
        Returns:
          (risk_level, risk_weight, risk_score, flag_type, evidence_excerpt, risk_reasons, detected_flags)
        """
        reasons: List[str] = []
        flags: List[str] = []
        best_score = 0.0
        highest_floor = "No Risk"
        primary_evidence: Optional[str] = None

        matched_rules = 0
        for pattern, weight_score, severity_floor, label, reason in cls.RISK_RULES:
            match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
            if match:
                matched_rules += 1
                best_score = max(best_score, weight_score)
                if matched_rules > 1:
                    best_score = min(98.0, best_score + 6.0)
                if cls.SEVERITY_RANK[severity_floor] > cls.SEVERITY_RANK[highest_floor]:
                    highest_floor = severity_floor
                reasons.append(reason)
                flags.append(label)
                if primary_evidence is None:
                    # Try extracting sentence around match start; for lookahead patterns (0,0) use first meaningful match
                    start, end = match.span()
                    if start == 0 and end == 0:
                        snippet = text.strip()
                        if len(snippet) > 260:
                            snippet = snippet[:257] + "..."
                        primary_evidence = snippet
                    else:
                        primary_evidence = _extract_matching_sentence(text, start, end)

        # Check green-flag / protective mitigations
        green_notes: List[str] = []
        for g_pat, g_note in cls.GREEN_FLAG_RULES:
            m = re.search(g_pat, text, re.IGNORECASE)
            if m:
                green_notes.append(g_note)
                if primary_evidence is None:
                    primary_evidence = _extract_matching_sentence(text, m.start(), m.end())

        # Determine final 4-tier severity level
        if matched_rules == 0:
            # No risk indicators matched!
            if green_notes or category in {"General Provisions & Boilerplate", "Confidentiality & NDA", "Compensation & Clawback"}:
                if green_notes:
                    risk_level = "No Risk"
                    final_score = 5.0
                    reasons = green_notes[:2]
                else:
                    # Check if purely introductory/boilerplate vs meaningful obligations
                    word_count = len(text.split())
                    if word_count < 22 or category == "General Provisions & Boilerplate":
                        risk_level = "No Risk"
                        final_score = 6.0
                        reasons = ["No risk indicators identified in this clause under the current analysis rules."]
                    else:
                        risk_level = "Low"
                        final_score = 22.0
                        reasons = ["Standard contractual obligation; review terms briefly to confirm they match your expectations."]
            else:
                # Specific legal category (e.g., Non-Compete, IP, Termination) without severe triggers -> Low Risk
                risk_level = "Low"
                final_score = 28.0
                reasons = [f"Contains a {category} provision, though no high-severity red-flag wording was detected."]
        else:
            # Reduce slightly ONLY if strong green-flag mitigations offset medium rules (never downgrade explicit High risk terms unless exempt)
            mitigation_drop = 0.0
            if highest_floor == "Medium" and green_notes:
                mitigation_drop = min(15.0, len(green_notes) * 10.0)
            final_score = round(max(10.0, min(98.0, best_score - mitigation_drop)), 1)

            if final_score >= 68.0 or highest_floor == "High":
                risk_level = "High"
            elif final_score >= 40.0 or highest_floor == "Medium":
                risk_level = "Medium"
            else:
                risk_level = "Low"

        weight = RISK_WEIGHTS[risk_level]
        flag_type = "red" if risk_level in {"High", "Medium"} else "green"

        # If flagged as red, ensure evidence_excerpt is always populated
        if primary_evidence is None:
            fallback = text.strip()
            primary_evidence = fallback[:260] + ("..." if len(fallback) > 260 else "")

        unique_reasons = list(dict.fromkeys(reasons))
        unique_flags = list(dict.fromkeys(flags))[:6]

        return risk_level, weight, final_score, flag_type, primary_evidence, unique_reasons, unique_flags
