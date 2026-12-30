import io
from xml.sax.saxutils import escape
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, KeepTogether
from app.models.analysis import AnalysisResult


class PDFReportGenerator:
    """
    Generates executive-ready PDF audit reports with:
      - Risk Score (documented 4-tier weighted formula)
      - Trust Score (analysis confidence + factor breakdown)
      - 4-tier distribution (No Risk, Low, Medium, High)
      - Red Flag & Green Flag summaries
      - Evidence-based clause audit with locations, explanations, and counter-proposals
    """

    @staticmethod
    def _color_for_level(level: str) -> str:
        if level == "High":
            return "#DC2626"
        if level == "Medium":
            return "#D97706"
        if level == "Low":
            return "#0284C7"
        return "#16A34A"

    @classmethod
    def generate_pdf(cls, analysis: AnalysisResult) -> bytes:
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=36,
            leftMargin=36,
            topMargin=36,
            bottomMargin=36,
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle("DocTitle", parent=styles["Heading1"], fontSize=18, leading=22, textColor=colors.HexColor("#0F172A"), spaceAfter=3)
        subtitle_style = ParagraphStyle("DocSubtitle", parent=styles["Normal"], fontSize=9, leading=13, textColor=colors.HexColor("#64748B"), spaceAfter=12)
        section_heading = ParagraphStyle("SectionHead", parent=styles["Heading2"], fontSize=12.5, leading=16, textColor=colors.HexColor("#0F172A"), spaceBefore=10, spaceAfter=6)
        body_style = ParagraphStyle("Body", parent=styles["Normal"], fontSize=8.8, leading=12.5, textColor=colors.HexColor("#334155"), spaceAfter=4)
        bullet_style = ParagraphStyle("Bullet", parent=styles["Normal"], fontSize=8.5, leading=12, textColor=colors.HexColor("#1E293B"), leftIndent=10, spaceAfter=3)
        clause_title_style = ParagraphStyle("ClauseTitle", parent=styles["Heading3"], fontSize=10, leading=13.5, textColor=colors.HexColor("#0F172A"), spaceAfter=2)
        quote_style = ParagraphStyle("LegalQuote", parent=styles["Italic"], fontSize=8.2, leading=11.5, textColor=colors.HexColor("#475569"), leftIndent=8, spaceAfter=3)

        story = []

        # Header
        story.append(Paragraph("LexiRisk — Legal & Employment Document Risk Report", title_style))
        story.append(
            Paragraph(
                f"Document: <b>{escape(analysis.filename)}</b> | "
                f"Format: {escape(analysis.file_type.upper())} ({escape(analysis.extraction_method)}) | "
                f"Pages: {analysis.page_count} | "
                f"Analyzed: {analysis.analyzed_at.strftime('%Y-%m-%d %H:%M UTC')}",
                subtitle_style,
            )
        )
        story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#0F172A"), spaceAfter=12))

        risk_hex = cls._color_for_level(analysis.overall_risk_level)
        summary_data = [
            [
                Paragraph("<b>Risk Level</b>", styles["Normal"]),
                Paragraph("<b>Risk Score</b>", styles["Normal"]),
                Paragraph("<b>Trust Score</b>", styles["Normal"]),
                Paragraph("<b>4-Tier Clauses (Total: %d)</b>" % analysis.total_clauses, styles["Normal"]),
            ],
            [
                Paragraph(f"<font color='{risk_hex}'><b>{escape(analysis.overall_risk_level.upper())}</b></font>", styles["Heading3"]),
                Paragraph(f"<b>{analysis.overall_risk_score:.0f} / 100</b>", styles["Heading3"]),
                Paragraph(f"<b>{analysis.trust_score:.0f} / 100</b>", styles["Heading3"]),
                Paragraph(
                    f"<font color='#DC2626'>High: {analysis.high_risk_count}</font> | "
                    f"<font color='#D97706'>Med: {analysis.medium_risk_count}</font> | "
                    f"<font color='#0284C7'>Low: {analysis.low_risk_count}</font> | "
                    f"<font color='#16A34A'>No Risk: {analysis.no_risk_count}</font>",
                    body_style,
                ),
            ],
        ]
        summary_table = Table(summary_data, colWidths=[105, 95, 95, 245])
        summary_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ]))
        story.append(summary_table)
        story.append(Spacer(1, 8))

        # Formula & Confidence note
        fb = analysis.formula_breakdown
        story.append(
            Paragraph(
                f"<b>Risk Score Formula:</b> round(100 × (0×{fb.p_nc} + 0.33×{fb.p_l} + 0.67×{fb.p_m} + 1.00×{fb.p_h}) / {fb.total_clauses or 1}) "
                f"= <b>{analysis.overall_risk_score:.0f}/100</b>",
                body_style,
            )
        )
        story.append(Paragraph(f"<b>Trust Score Basis:</b> {escape(analysis.trust_breakdown.explanation)}", body_style))

        # Executive Summary
        story.append(Paragraph("Executive Summary", section_heading))
        story.append(Paragraph(escape(analysis.executive_summary), body_style))

        # Key Findings
        if analysis.key_findings:
            story.append(Paragraph("Key Red Flag Findings", section_heading))
            for finding in analysis.key_findings:
                story.append(Paragraph(f"• {escape(finding)}", bullet_style))

        story.append(HRFlowable(width="100%", thickness=0.6, color=colors.HexColor("#CBD5E1"), spaceBefore=8, spaceAfter=10))

        # Detailed Clauses
        story.append(Paragraph("Evidence-Based Clause Audit", section_heading))
        for clause in analysis.clauses:
            badge_hex = cls._color_for_level(clause.risk_level)
            flag_label = "RED FLAG" if clause.flag_type == "red" else "GREEN FLAG"
            block = [
                Paragraph(
                    f"<b>{escape(clause.title)}</b> &nbsp;|&nbsp; <i>{escape(clause.clause_category)}</i> &nbsp;|&nbsp; "
                    f"{escape(clause.location)} &nbsp;|&nbsp; "
                    f"<font color='{badge_hex}'><b>[{flag_label} · {escape(clause.risk_level)} · {clause.risk_score:.0f}/100]</b></font>",
                    clause_title_style,
                ),
                Paragraph(f"<b>Plain English:</b> {escape(clause.plain_english)}", body_style),
            ]
            if clause.evidence_excerpt:
                block.append(Paragraph(f"<b>Extracted Evidence:</b> \"{escape(clause.evidence_excerpt)}\"", quote_style))
            if clause.risk_reasons:
                block.append(Paragraph(f"<b>Reason:</b> {escape('; '.join(clause.risk_reasons))}", body_style))
            if clause.recommendations:
                block.append(Paragraph("<b>Recommended Action:</b>", body_style))
                for rec in clause.recommendations[:3]:
                    block.append(Paragraph(f"• {escape(rec)}", bullet_style))
            block.append(Spacer(1, 5))
            block.append(HRFlowable(width="100%", thickness=0.3, color=colors.HexColor("#E2E8F0"), spaceAfter=7))
            story.append(KeepTogether(block))

        # Disclaimer
        story.append(Spacer(1, 10))
        story.append(
            Paragraph(
                f"<b>Disclaimer:</b> {escape(analysis.disclaimer)} Enforceability of individual clauses requires jurisdiction-specific review by a qualified lawyer.",
                ParagraphStyle("Disclaimer", parent=styles["Italic"], fontSize=7.8, leading=11, textColor=colors.HexColor("#64748B")),
            )
        )

        doc.build(story)
        pdf_bytes = buffer.getvalue()
        buffer.close()
        return pdf_bytes
