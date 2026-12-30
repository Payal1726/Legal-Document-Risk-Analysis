import re
from typing import Tuple, Dict

class ClauseClassifier:
    """
    Classifies legal and employment clauses into domain categories using weighted
    title patterns and legal keyword density.
    """

    CATEGORIES = {
        "Non-Compete": {
            "keywords": [
                r"\bnon-?compete\b", r"\brestrictive covenant\b", r"\bcompetitive business\b",
                r"\bcompeting (business|organization|company|entity|activity)\b",
                r"\bengag(e|ing) in any (similar|competing)\b", r"\brestriction on competition\b",
                r"\bsimilar business\b", r"\bcompete directly or indirectly\b", r"\brestraint of trade\b",
                r"\bprovide services to any competing\b", r"\bwork for,? establish\b"
            ],
            "title_patterns": [r"non-?compete", r"covenant not to compete", r"competition", r"restrictive covenant"]
        },
        "Employment Bond & Lock-in": {
            "keywords": [
                r"\bemployment bond\b", r"\bservice bond\b", r"\block-?in period\b",
                r"\bminimum (service )?period\b", r"\btraining (bond|cost|expense)\b",
                r"\bresigns? before completing\b", r"\bpenalty of\b", r"\bliquidated damages\b",
                r"\bforfeit\b", r"\bservice commitment\b"
            ],
            "title_patterns": [r"\bbond\b", r"lock-?in", r"employment period", r"minimum period", r"service agreement"]
        },
        "Termination": {
            "keywords": [
                r"\bterminat(e|ed|ing|ion)\b", r"\bwith or without cause\b", r"\bnotice period\b",
                r"\bimmediate termination\b", r"\bseverance\b", r"\bwritten notice\b",
                r"\bgross misconduct\b", r"\bsuspend or terminate\b", r"\baccount(s)?\b.*\bterminat",
                r"\bgrounds for discharge\b", r"\bdismiss(al|ed)?\b"
            ],
            "title_patterns": [r"terminat(e|ion)", r"discharge", r"separation", r"notice", r"suspension", r"exit"]
        },
        "Intellectual Property": {
            "keywords": [
                r"\bintellectual property\b", r"\binventions?\b", r"\bwork(s)? for hire\b",
                r"\bassign(s|ed|ment)?\b.*\brights\b", r"\bpatent(s)?\b", r"\bcopyright(s)?\b",
                r"\bmoral rights\b", r"\bcreative work\b", r"\bproprietary rights\b",
                r"\bsole and exclusive property\b", r"\boutside working hours\b",
                r"\birrevocable,? royalty-?free\b", r"\bcontent uploaded\b", r"\blicense to use\b"
            ],
            "title_patterns": [r"intellectual property", r"inventions?", r"ownership", r"proprietary rights", r"work made for hire", r"user content", r"license"]
        },
        "Indemnification": {
            "keywords": [
                r"\bindemnif(y|ication|ied|ies)\b", r"\bhold harmless\b", r"\bdefend and hold\b",
                r"\bthird-?party claims\b", r"\blegal expenses\b", r"\battorney('?s)? fees\b",
                r"\breimburse\b.*\b(loss|claim|damage)"
            ],
            "title_patterns": [r"indemnif(y|ication)", r"hold harmless", r"defense"]
        },
        "Limitation of Liability": {
            "keywords": [
                r"\blimitation of liability\b", r"\blimited liability\b", r"\bconsequential (damages|losses)\b",
                r"\bpunitive damages\b", r"\bindirect,? incidental\b", r"\bpersonally responsible\b",
                r"\bnot be responsible for any\b", r"\bfinancial loss\b", r"\bdata loss\b",
                r"\bservice interruption\b", r"\baggregate liability\b", r"\bcap on liability\b",
                r"\bdisclaimer of warranties\b", r"\bas is\b", r"\bwithout warranties\b"
            ],
            "title_patterns": [r"limitation of liability", r"liability", r"disclaimer", r"warranties"]
        },
        "Dispute Resolution & Arbitration": {
            "keywords": [
                r"\barbitrat(e|ion)\b", r"\bdispute resolution\b", r"\bexclusive jurisdiction\b",
                r"\bgoverning law\b", r"\bwaive(r|s)? of jury trial\b", r"\bclass action\b",
                r"\bvenue\b", r"\bmediation\b", r"\blocation selected by\b", r"\bany dispute shall\b"
            ],
            "title_patterns": [r"dispute", r"arbitrat(e|ion)", r"governing law", r"jurisdiction", r"venue"]
        },
        "Confidentiality & NDA": {
            "keywords": [
                r"\bconfidential(ity)?\b", r"\bnon-?disclosure\b", r"\btrade secret(s)?\b",
                r"\bconfidential information\b", r"\bproprietary (data|information)\b",
                r"\bdisclose any information\b", r"\bnon-?public\b", r"\breturn of (company )?property\b",
                r"\bobligation of confidentiality\b"
            ],
            "title_patterns": [r"confidential(ity)?", r"non-?disclosure", r"nda", r"trade secret", r"return of"]
        },
        "Unilateral Modification": {
            "keywords": [
                r"\bsole discretion\b", r"\bmodify (these |any )?(terms|employment|policy|conditions|agreement)\b",
                r"\bamend (this|these)\b", r"\bwithout (prior )?(notice|notifying|consent)\b",
                r"\bat any time\b", r"\bchange(s)? to (the|these) terms\b", r"\breserves the right to\b",
                r"\bcontinued (use|employment) constitutes\b"
            ],
            "title_patterns": [r"modification", r"changes? to terms", r"amendment", r"policy modification", r"updates"]
        },
        "Compensation & Clawback": {
            "keywords": [
                r"\bcompensation\b", r"\bsalary\b", r"\bdeduct(ion|ions)?\b", r"\bwithhold\b",
                r"\bclawback\b", r"\bfinal settlement\b", r"\bbonus\b", r"\bwages\b",
                r"\bremuneration\b", r"\boverpayment\b", r"\bpay(ment)? schedule\b"
            ],
            "title_patterns": [r"compensation", r"remuneration", r"salary", r"clawback", r"deduction", r"final settlement", r"payroll"]
        },
        "Payments, Refunds & Auto-Renewal": {
            "keywords": [
                r"\bnon-?refundable\b", r"\brefund(s)?\b", r"\bauto-?renew(al|s|ed)?\b",
                r"\bautomatically renew\b", r"\bsubscription(s)?\b", r"\bbilling\b",
                r"\brecurring charge\b", r"\bcancel(lation)?\b"
            ],
            "title_patterns": [r"payment", r"refund", r"billing", r"subscription", r"renewal"]
        },
        "Non-Solicitation": {
            "keywords": [
                r"\bnon-?solicit(ation)?\b", r"\bsolicit customers\b", r"\bentice away\b",
                r"\bpoach employees\b", r"\binduce any employee\b", r"\bsolicit clients\b"
            ],
            "title_patterns": [r"non-?solicit(ation)?", r"solicitation"]
        },
        "Data Privacy & Retention": {
            "keywords": [
                r"\bpersonal (data|information)\b", r"\bcookies?\b", r"\bthird[- ]part(y|ies)\b",
                r"\bcommercial purposes\b", r"\btrack(ing)?\b", r"\bgdpr\b", r"\bccpa\b",
                r"\bsell your data\b", r"\bretain personal\b", r"\baccount deletion\b",
                r"\bmarketing purposes\b", r"\blocation(al)? data\b", r"\bdevice identifier\b"
            ],
            "title_patterns": [r"privacy", r"data collection", r"data retention", r"cookies", r"information we collect", r"tracking"]
        }
    }

    GENERIC_CATEGORY = "General Provisions & Boilerplate"

    @classmethod
    def classify(cls, title: str, text: str) -> Tuple[str, float]:
        """
        Classifies clause text and title.
        Returns (best_category_name, confidence_score).
        """
        combined = f"{title} {text}".lower()
        title_lower = title.lower()

        category_scores: Dict[str, float] = {}

        for category, rules in cls.CATEGORIES.items():
            score = 0.0
            for title_pat in rules["title_patterns"]:
                if re.search(title_pat, title_lower):
                    score += 5.5
                    break

            for kw in rules["keywords"]:
                matches = re.findall(kw, combined)
                if matches:
                    score += min(len(matches), 3) * 1.6

            if score > 0:
                category_scores[category] = score

        if not category_scores:
            return cls.GENERIC_CATEGORY, 0.50

        best_category = max(category_scores, key=category_scores.get)
        raw_score = category_scores[best_category]
        confidence = min(0.98, 0.48 + (raw_score * 0.08))
        return best_category, round(confidence, 2)
