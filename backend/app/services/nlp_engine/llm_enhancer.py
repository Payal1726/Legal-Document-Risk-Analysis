import os
import json
import logging
from typing import Optional, Dict
from app.config import settings

logger = logging.getLogger("legal_risk.llm")

class LLMEnhancer:
    """
    Optional LLM provider that enriches the deterministic NLP results with
    deep generative reasoning, nuance extraction, and polished plain-language advice
    when an API key is available.
    """

    @classmethod
    def is_available(cls) -> bool:
        return bool(settings.GEMINI_API_KEY or settings.OPENAI_API_KEY) and settings.USE_LLM_ENHANCEMENT

    @classmethod
    async def enhance_analysis(cls, document_text: str, deterministic_result: Dict) -> Dict:
        """
        Enhances the executive summary and key findings using LLM if configured.
        Falls back seamlessly to the deterministic result if unavailable.
        """
        if not cls.is_available():
            return deterministic_result

        # If Gemini key is available
        if settings.GEMINI_API_KEY:
            try:
                import httpx
                prompt = (
                    "You are an expert legal counsel specialized in employment contracts and terms of service. "
                    "Review this document text snippet and the preliminary deterministic analysis:\n\n"
                    f"PRELIMINARY RISK SCORE: {deterministic_result.get('overall_risk_score')}\n"
                    f"HIGH RISK CLAUSES COUNT: {deterministic_result.get('high_risk_count')}\n\n"
                    f"DOCUMENT EXCERPT:\n{document_text[:3500]}\n\n"
                    "Respond with a JSON object containing:\n"
                    "{\n"
                    '  "executive_summary": "2-3 concise sentences summarizing key risks",\n'
                    '  "top_critical_flags": ["bullet 1", "bullet 2", "bullet 3"]\n'
                    "}\n"
                    "Only output valid JSON."
                )

                url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={settings.GEMINI_API_KEY}"
                payload = {
                    "contents": [{"parts": [{"text": prompt}]}]
                }
                
                async with httpx.AsyncClient(timeout=15.0) as client:
                    resp = await client.post(url, json=payload)
                    if resp.status_code == 200:
                        data = resp.json()
                        raw_answer = data["candidates"][0]["content"]["parts"][0]["text"].strip()
                        # Clean json backticks if any
                        clean_json = raw_answer.replace("```json", "").replace("```", "").strip()
                        parsed = json.loads(clean_json)
                        if "executive_summary" in parsed and parsed["executive_summary"]:
                            deterministic_result["executive_summary"] = parsed["executive_summary"]
                        if "top_critical_flags" in parsed and parsed["top_critical_flags"]:
                            deterministic_result["top_critical_flags"] = parsed["top_critical_flags"]
                        logger.info("Successfully enhanced analysis with Gemini LLM.")
            except Exception as e:
                logger.warning(f"LLM enhancement failed or timed out: {e}. Using deterministic analysis.")

        return deterministic_result

