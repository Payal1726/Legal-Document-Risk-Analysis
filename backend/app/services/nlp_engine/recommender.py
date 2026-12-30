from typing import List

class RecommendationEngine:
    """
    Generates actionable, strategic negotiation advice and balanced counter-clauses
    tailored to the detected risk category and severity level.
    """

    @classmethod
    def recommend(cls, category: str, risk_level: str, text: str, reasons: List[str]) -> List[str]:
        if risk_level == "No Risk":
            return ["No changes needed—retain this balanced language as written."]

        recs: List[str] = []
        lower = text.lower()

        if category == "Employment Bond & Lock-in":
            recs.append("Request removing the flat penalty or capping any repayment strictly to documented, verifiable training costs.")
            recs.append("Make any bond repayment pro-rated monthly so it decreases as you complete service.")
            recs.append("Verify local labor law enforceability of service bonds before signing.")
        elif category == "Non-Compete":
            recs.append("Limit duration to at most 6 months rather than multiple years.")
            recs.append("Restrict geography to a specific radius or markets where you actively worked—never worldwide.")
            recs.append("Void the restriction if terminated without cause or laid off.")
        elif category == "Termination":
            recs.append("Request a mutual written notice period of 30–60 days before termination.")
            recs.append("Add written reasons and a 14–30 day cure period before termination for cause.")
            recs.append("Negotiate explicit severance pay if terminated without cause.")
        elif category == "Intellectual Property":
            if "content" in lower or "upload" in lower:
                recs.append("Limit the license strictly to what is needed to host and display your content—not selling it.")
                recs.append("Ensure the license terminates once you delete your content or account.")
            else:
                recs.append("Attach a Prior Inventions list protecting all existing personal projects and open-source code.")
                recs.append("Explicitly exempt work created on personal time using personal equipment without company data.")
        elif category == "Indemnification":
            recs.append("Make indemnification mutual so the company covers actions taken in good faith.")
            recs.append("Cap your financial liability (e.g., to 6–12 months of fees/salary) and exclude indirect losses.")
        elif category == "Limitation of Liability":
            recs.append("Remove unlimited personal liability for indirect or consequential losses.")
            recs.append("Ensure liability caps apply equally to both parties and do not excuse negligence or data loss.")
        elif category == "Dispute Resolution & Arbitration":
            recs.append("Change the venue to your local city/county or mutual jurisdiction.")
            recs.append("Require the company to cover arbitration administrative fees and clarify if you can opt out.")
        elif category == "Confidentiality & NDA":
            recs.append("Set a 2–3 year expiration for general business confidentiality (excluding true trade secrets).")
            recs.append("Add standard exclusions for publicly known or independently developed information.")
        elif category == "Unilateral Modification":
            recs.append("Require mutual written consent for material changes to terms, pay, or benefits.")
            recs.append("Require at least 30 days' advance written notice before non-material updates take effect.")
        elif category == "Compensation & Clawback":
            recs.append("Require written itemized consent before any salary deductions are made.")
            recs.append("Set a hard deadline (e.g., within 15–30 days of exit) for final settlement disbursement.")
        elif category == "Payments, Refunds & Auto-Renewal":
            recs.append("Add pro-rated refunds for canceled or undelivered services.")
            recs.append("Require advance reminder emails (e.g., 7–14 days) and easy cancellation before auto-renewal.")
        elif category == "Data Privacy & Retention":
            recs.append("Require explicit opt-in consent before sharing personal data with third parties.")
            recs.append("Request a clear data deletion timeline (e.g., 30 days after account closure).")
        elif category == "Non-Solicitation":
            recs.append("Limit non-solicitation only to clients or coworkers you directly worked with over the past 6–12 months.")

        if not recs:
            if risk_level == "High":
                recs = [
                    "Consult a qualified attorney in your jurisdiction to redline this clause before signing.",
                    "Ask for mutual, clearly capped obligations rather than open-ended unilateral rights.",
                ]
            elif risk_level == "Medium":
                recs = [
                    "Request clearer definitions, timeframes, and written notice procedures.",
                    "Verify whether standard exceptions or carveouts apply.",
                ]
            else:
                recs = ["Standard term—confirm the wording matches what was agreed verbally."]

        return recs[:4]

    @classmethod
    def generate_counter_clause(cls, category: str, risk_level: str, text: str) -> str:
        if risk_level == "No Risk":
            return "\"Existing clause language is balanced and requires no redline.\""

        templates = {
            "Employment Bond & Lock-in": (
                "\"Any employer-funded external certification cost exceeding standard onboarding shall be documented "
                "in advance and subject to pro-rata reimbursement (1/12th forgiven per completed month of service) "
                "solely upon voluntary resignation, capped at actual invoiced cost.\""
            ),
            "Non-Compete": (
                "\"For a period not exceeding six (6) months after separation, Employee agrees not to directly "
                "provide competing services within a twenty-five (25) mile radius to clients actively managed in "
                "the preceding twelve (12) months. Void if terminated without Cause.\""
            ),
            "Termination": (
                "\"Either party may terminate upon thirty (30) days' advance written notice. Termination without Cause "
                "entitles Employee to severance pay of three (3) months base salary. Alleged Cause requires written "
                "notice and a thirty (30) day opportunity to cure.\""
            ),
            "Intellectual Property": (
                "\"Employee assigns IP developed solely during working hours using Employer resources and within "
                "contracted duties. Personal projects created off-hours on personal equipment without Employer "
                "confidential information remain Employee's sole property.\""
            ),
            "Indemnification": (
                "\"Indemnification shall be mutual for authorized acts performed in good faith. Individual liability "
                "shall not exceed six (6) months of compensation/fees paid, excluding consequential or punitive damages.\""
            ),
            "Limitation of Liability": (
                "\"Neither party's aggregate liability shall exceed total fees/compensation paid over the prior "
                "twelve (12) months, excluding confidentiality breaches, gross negligence, or willful misconduct.\""
            ),
            "Dispute Resolution & Arbitration": (
                "\"Disputes shall first proceed to good-faith mediation. Unresolved disputes go to binding arbitration "
                "in the user/employee's local jurisdiction, with administrative fees borne by the Company.\""
            ),
            "Unilateral Modification": (
                "\"Material amendments to terms, compensation, or benefits require written mutual agreement with at "
                "least thirty (30) days' advance notice.\""
            ),
            "Confidentiality & NDA": (
                "\"Confidentiality lasts three (3) years post-termination (trade secrets as protected by law) and "
                "excludes public knowledge, independently developed data, or legally mandated disclosures.\""
            ),
            "Compensation & Clawback": (
                "\"Deductions require written itemized authorization except as required by law. Final settlement and "
                "all accrued wages shall be paid within fifteen (15) days of separation.\""
            ),
            "Payments, Refunds & Auto-Renewal": (
                "\"Auto-renewals require at least seven (7) days' prior email reminder and one-click cancellation. "
                "Pro-rated refunds apply if service is unavailable or materially defective.\""
            ),
            "Data Privacy & Retention": (
                "\"Personal data is shared with third parties solely with explicit opt-in consent or as legally required. "
                "Account deletion permanently purges personal data within thirty (30) days unless legally retained.\""
            ),
            "Non-Solicitation": (
                "\"For twelve (12) months post-separation, Employee will not directly solicit coworkers they managed. "
                "Public job postings and unprompted inquiries are excluded.\""
            ),
        }
        return templates.get(
            category,
            "\"Both parties agree to perform obligations under this clause in mutual good faith, with reasonable written notice before asserting any breach.\""
        )
