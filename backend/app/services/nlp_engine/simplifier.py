class PlainEnglishSimplifier:
    """
    Translates complex legal clauses into clear, plain-English explanations
    tailored to the detected risk level, category, and specific wording.
    """

    @classmethod
    def simplify(cls, category: str, risk_level: str, text: str, reasons: list) -> str:
        lower = text.lower()

        if risk_level == "No Risk":
            if reasons and "Standard" not in reasons[0]:
                return f"No significant risk was detected here. {reasons[0]}"
            return "This appears to be a straightforward or introductory provision with no risky restrictions detected."

        if category == "Employment Bond & Lock-in":
            if risk_level == "High":
                return "You are locked into working here for a fixed term and must pay a steep monetary penalty if you resign early—even for valid personal or career reasons."
            return "Sets a minimum service commitment or bond period. Confirm how repayment is calculated if you leave early."

        if category == "Non-Compete":
            if "worldwide" in lower or "global" in lower or "anywhere" in lower:
                return "After leaving, you are barred from working for any similar or competing business anywhere in the world, which can severely limit your future livelihood."
            if any(k in lower for k in ["2 year", "two year", "3 year", "three year", "4 year", "5 year"]):
                return "Prevents you from working in competing roles or starting a similar business for multiple years after leaving—much longer than typical industry norms."
            if risk_level == "High":
                return "Places strict post-employment limits on which organizations you can work for next."
            return "Sets a limited post-employment restriction on competing with the employer."

        if category == "Termination":
            if risk_level == "High":
                return "The company can terminate your employment or suspend your account abruptly—without advance notice, explanation, or severance pay."
            if "notice period" in lower:
                return "Defines how much advance written warning is required before ending the agreement."
            return "Outlines the conditions under which either party can end this agreement."

        if category == "Intellectual Property":
            if any(k in lower for k in ["personal time", "own time", "outside", "personal equipment"]):
                return "The company claims ownership over inventions, code, or ideas you build—even on your personal time outside work or on your own devices."
            if "permanent" in lower or "irrevocable" in lower:
                return "You permanently hand over broad, royalty-free rights for the company to reuse, modify, or sell content you upload."
            if risk_level == "High":
                return "Transfers very broad intellectual property rights to the company without clearly carving out your personal or pre-existing work."
            return "Specifies that work created directly for the company during working hours belongs to the employer."

        if category == "Indemnification":
            if risk_level == "High":
                return "If the company faces lawsuits, damages, or legal bills connected to this agreement, you may have to pay those costs yourself—even beyond your control."
            return "Defines who pays legal defense costs and damages if a third-party dispute occurs."

        if category == "Limitation of Liability":
            if "personally responsible" in lower:
                return "Makes you personally responsible for all types of company losses—including indirect and consequential damages—with no upper dollar cap."
            if risk_level == "High":
                return "The company shields itself from responsibility for financial loss, data loss, or service failures while shifting the risk onto you."
            return "Limits the maximum financial damages either party can claim in a dispute."

        if category == "Dispute Resolution & Arbitration":
            if "class action" in lower:
                return "You waive your right to join other workers or users in a group (class-action) lawsuit."
            if "jury trial" in lower:
                return "You give up your right to a court trial by jury and must use private arbitration instead."
            if "location selected by" in lower:
                return "Disputes cannot go to regular local court—you must use private arbitration at a location chosen solely by the company."
            return "Sets the governing law, venue, or arbitration procedure for resolving disputes."

        if category == "Confidentiality & NDA":
            if "indefinitely" in lower or "perpetual" in lower:
                return "Bars you from ever sharing any company-related information forever—potentially even after it becomes public knowledge."
            return "Requires keeping non-public business secrets and sensitive company information private."

        if category == "Unilateral Modification":
            return "The company can change rules, contract terms, benefits, or pay policies whenever it wants—without asking your consent or notifying you in advance."

        if category == "Compensation & Clawback":
            if "deduct" in lower or "withhold" in lower:
                return "Allows the company to deduct money from your salary or hold back your final paycheck based solely on management's judgment."
            if "clawback" in lower:
                return "Lets the company demand repayment of bonuses or relocation allowances if you depart before a set period."
            return "Covers salary, deductions, bonus entitlements, and final settlement payment rules."

        if category == "Payments, Refunds & Auto-Renewal":
            if "non-refundable" in lower:
                return "All payments are strictly non-refundable, meaning you cannot recover your money even if a service fails or you cancel early."
            if "auto" in lower and "renew" in lower:
                return "Your subscription renews and bills automatically without asking for confirmation first."
            return "Explains payment, billing, cancellation, or renewal terms."

        if category == "Data Privacy & Retention":
            if "indefinitely" in lower or "after account deletion" in lower:
                return "The company can keep storing your personal data forever—even after you delete your account."
            if risk_level == "High":
                return "Allows sharing or using your personal data with outside third parties for commercial purposes without asking for your consent."
            return "Describes how your personal data is collected, used, and protected."

        if category == "Non-Solicitation":
            return "Restricts you from recruiting current coworkers or approaching existing clients after you leave."

        if reasons:
            return reasons[0]
        return "Standard contractual clause outlining responsibilities between the parties."
