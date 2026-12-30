import re
from typing import List, Dict, Optional, Tuple

PAGE_MARKER_LINE_RE = re.compile(r"^\[\[PAGE_(\d+)\]\]$")
INLINE_PAGE_MARKER_RE = re.compile(r"\[\[PAGE_(\d+)\]\]")


class ClauseSegmenter:
    """
    Splits legal and employment documents into distinct clause segments while
    tracking approximate source page numbers from [[PAGE_N]] markers.
    Handles:
      - Standalone headers ("SECTION 1. NON-COMPETE", "ARTICLE II", "TERMINATION:")
      - Inline numbered clauses ("1. Employment Period: The employee agrees...")
      - Numbered list clauses ("2. Users agree that all payments...")
      - Double-newline paragraph blocks
    """

    STANDALONE_HEADER_RE = re.compile(
        r"^[ \t]*(?:"
        r"(?:SECTION|ARTICLE|CLAUSE)\s+([0-9IVXLCDM]+(?:\.[0-9]+)*[:.\-–]?\s*[^\n]{0,80})|"
        r"([0-9]+(?:\.[0-9]+)*\.?\s+[A-Z][A-Za-z0-9 &/\-(),'\"]{2,65}:?)|"
        r"([A-Z][A-Z0-9 &/\-]{3,58}:?)"
        r")[ \t]*$"
    )

    # Inline clause starting with "1. Title: body..." or "1. Body..."
    INLINE_NUMBERED_TITLE_RE = re.compile(
        r"^[ \t]*(\d+(?:\.\d+)*)[.)]\s+([A-Z][A-Za-z0-9 &/\-]{2,45}):\s+(.+)$"
    )
    INLINE_NUMBERED_BODY_RE = re.compile(
        r"^[ \t]*(\d+(?:\.\d+)*)[.)]\s+(.+)$"
    )

    @classmethod
    def _clean_segment_text(cls, text: str) -> str:
        text = INLINE_PAGE_MARKER_RE.sub("", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    @classmethod
    def segment_with_meta(cls, text: str) -> Tuple[List[Dict[str, Optional[str]]], str]:
        """
        Returns (segments, segmentation_mode).
        Each segment has: section_number, title, text, page_number.
        """
        if not text or not text.strip():
            return [], "single"

        cleaned_text = text.replace("\r\n", "\n").replace("\r", "\n")
        has_page_markers = bool(INLINE_PAGE_MARKER_RE.search(cleaned_text))
        lines = cleaned_text.split("\n")

        segments: List[Dict] = []
        current_page: Optional[int] = 1 if has_page_markers else None
        seg_page: Optional[int] = current_page
        current_title = "Preamble / Introduction"
        current_section: Optional[str] = None
        current_lines: List[str] = []
        structured_hits = 0

        def flush():
            nonlocal current_lines, seg_page, current_title, current_section
            body = cls._clean_segment_text("\n".join(current_lines))
            if len(body) >= 18:
                segments.append({
                    "section_number": current_section,
                    "title": current_title.strip() or f"Clause {len(segments) + 1}",
                    "text": body,
                    "page_number": seg_page,
                })
            current_lines = []

        for raw_line in lines:
            stripped = raw_line.strip()
            if not stripped:
                if current_lines:
                    current_lines.append("")
                continue

            # Track page marker transitions
            page_match = PAGE_MARKER_LINE_RE.match(stripped)
            if page_match:
                current_page = int(page_match.group(1))
                if not current_lines:
                    seg_page = current_page
                continue

            # Remove any inline page markers accidentally attached to text
            inline_pages = INLINE_PAGE_MARKER_RE.findall(stripped)
            if inline_pages:
                current_page = int(inline_pages[-1])
                stripped = INLINE_PAGE_MARKER_RE.sub("", stripped).strip()
                if not stripped:
                    continue

            # Case 1: Inline numbered clause WITH heading ("1. Employment Period: body...")
            inline_titled = cls.INLINE_NUMBERED_TITLE_RE.match(stripped)
            if inline_titled:
                flush()
                sec_num, heading, body_start = inline_titled.groups()
                current_section = sec_num
                current_title = f"{sec_num}. {heading.strip()}"
                seg_page = current_page
                current_lines = [body_start.strip()]
                structured_hits += 1
                continue

            # Case 2: Inline numbered clause starting a sentence ("1. Users agree that all payments...")
            inline_body = cls.INLINE_NUMBERED_BODY_RE.match(stripped)
            if inline_body and len(stripped) > 45 and not stripped.isupper():
                flush()
                sec_num, body_start = inline_body.groups()
                words = body_start.strip().split()
                short_title = " ".join(words[:6]).rstrip(",.;:")
                if len(words) > 6:
                    short_title += "..."
                current_section = sec_num
                current_title = f"Clause {sec_num}: {short_title}"
                seg_page = current_page
                current_lines = [body_start.strip()]
                structured_hits += 1
                continue

            # Case 3: Standalone header line ("SECTION 1. NON-COMPETE", "TERMINATION:")
            header_match = cls.STANDALONE_HEADER_RE.match(stripped)
            is_short_header = (
                header_match is not None
                and len(stripped) <= 85
                and not stripped.endswith(".")
            ) or (
                stripped.isupper()
                and 4 <= len(stripped) <= 65
                and any(ch.isalpha() for ch in stripped)
                and not stripped.endswith(".")
            )

            # Avoid treating normal document title right at top as empty clause splitter when followed immediately by another header
            if is_short_header:
                # If we haven't collected body lines yet, merge/replace title nicely
                if current_lines:
                    flush()
                sec_match = re.match(
                    r"^(?:SECTION|ARTICLE|CLAUSE\s+)?([0-9IVXLCDM]+(?:\.[0-9]+)*)",
                    stripped,
                    re.IGNORECASE,
                )
                current_section = sec_match.group(1) if sec_match else None
                current_title = stripped.rstrip(":").strip()
                seg_page = current_page
                if re.match(r"^(?:SECTION|ARTICLE|CLAUSE|\d+\.)", stripped, re.IGNORECASE):
                    structured_hits += 1
                continue

            if not current_lines:
                seg_page = current_page
            current_lines.append(stripped)

        flush()

        # Fallback: split by double newlines if only 0-1 chunks emerged
        if len(segments) <= 1:
            no_markers = cls._clean_segment_text(cleaned_text)
            paragraphs = [p.strip() for p in re.split(r"\n\s*\n+", no_markers) if len(p.strip()) >= 25]
            if len(paragraphs) > 1:
                segments = []
                for idx, para in enumerate(paragraphs, 1):
                    first = re.split(r"(?<=[.!?])\s+|\n", para)[0][:60].strip()
                    segments.append({
                        "section_number": str(idx),
                        "title": f"Clause {idx}: {first}",
                        "text": para,
                        "page_number": 1 if has_page_markers else None,
                    })
                return segments, "paragraph"

        if not segments:
            fallback_text = cls._clean_segment_text(cleaned_text)
            if len(fallback_text) >= 10:
                return [{
                    "section_number": "1",
                    "title": "Document Provisions",
                    "text": fallback_text,
                    "page_number": 1 if has_page_markers else None,
                }], "single"
            return [], "single"

        mode = "structured" if structured_hits >= 2 else "paragraph"
        return segments, mode

    @classmethod
    def segment(cls, text: str) -> List[Dict[str, Optional[str]]]:
        """Backward-compatible wrapper returning segment dicts."""
        segments, _ = cls.segment_with_meta(text)
        return segments
