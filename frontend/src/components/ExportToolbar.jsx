import React, { useState } from 'react';
import { Download, Copy, Check, FileDown } from 'lucide-react';
import apiService from '../services/api';

export default function ExportToolbar({ analysis }) {
  const [copiedSummary, setCopiedSummary] = useState(false);

  if (!analysis) return null;

  const noRiskCount = analysis.no_risk_count ?? 0;
  const trustScore = Math.round(analysis.trust_score ?? 0);

  const handleCopySummary = () => {
    const text = `LEXIRISK PRELIMINARY AUDIT SUMMARY
Document: ${analysis.filename}
Risk Level: ${analysis.overall_risk_level.toUpperCase()} | Risk Score: ${Math.round(analysis.overall_risk_score)}/100 | Trust Score: ${trustScore}/100
Clauses: ${analysis.total_clauses} (High: ${analysis.high_risk_count}, Medium: ${analysis.medium_risk_count}, Low: ${analysis.low_risk_count}, No Risk: ${noRiskCount})

Summary:
${analysis.executive_summary}

Key Findings:
${(analysis.key_findings || []).map((f) => `• ${f}`).join('\n')}

Note: Preliminary risk analysis only — not legally binding advice.`;
    navigator.clipboard.writeText(text);
    setCopiedSummary(true);
    setTimeout(() => setCopiedSummary(false), 2000);
  };

  const handleExportMarkdown = () => {
    let md = `# LexiRisk Audit Report: ${analysis.filename}\n\n`;
    md += `- **Date:** ${new Date(analysis.analyzed_at).toLocaleString()}\n`;
    md += `- **Risk Level:** ${analysis.overall_risk_level}\n`;
    md += `- **Risk Score:** ${Math.round(analysis.overall_risk_score)}/100\n`;
    md += `- **Trust Score:** ${trustScore}/100\n`;
    md += `- **Distribution:** High ${analysis.high_risk_count} | Medium ${analysis.medium_risk_count} | Low ${analysis.low_risk_count} | No Risk ${noRiskCount}\n\n`;
    md += `## Executive Summary\n${analysis.executive_summary}\n\n`;
    md += `## Key Red Flag Findings\n${(analysis.key_findings || []).map((f) => `- ${f}`).join('\n')}\n\n`;
    md += `## Evidence-Based Clause Breakdown\n\n`;
    (analysis.clauses || []).forEach((c, idx) => {
      md += `### ${idx + 1}. ${c.title} — ${c.clause_category} [${c.risk_level} · ${Math.round(c.risk_score)}/100]\n`;
      md += `**Location:** ${c.location || `Clause ${idx + 1}`}\n\n`;
      if (c.evidence_excerpt) md += `> "${c.evidence_excerpt}"\n\n`;
      md += `**Plain English:** ${c.plain_english}\n\n`;
      if (c.risk_reasons?.length) md += `**Reason:** ${c.risk_reasons.join('; ')}\n\n`;
      if (c.recommendations?.length) md += `**Recommendations:**\n${c.recommendations.map((r) => `- ${r}`).join('\n')}\n\n`;
    });
    md += `---\n*Disclaimer: Preliminary automated risk analysis — not legally binding advice.*\n`;

    const blob = new Blob([md], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${analysis.filename.replace(/\s+/g, '_')}_Audit.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="flex flex-wrap items-center gap-2 shrink-0">
      <button
        type="button"
        onClick={() => window.open(apiService.getPdfReportUrl(analysis.id), '_blank')}
        className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 text-white text-xs font-bold shadow-sm transition-colors"
      >
        <Download className="w-3.5 h-3.5" />
        <span>PDF Report</span>
      </button>
      <button
        type="button"
        onClick={handleCopySummary}
        className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl border border-slate-200 bg-white hover:bg-slate-50 text-slate-700 text-xs font-semibold transition-colors"
      >
        {copiedSummary ? (
          <>
            <Check className="w-3.5 h-3.5 text-emerald-600" />
            <span className="text-emerald-700">Copied</span>
          </>
        ) : (
          <>
            <Copy className="w-3.5 h-3.5 text-slate-500" />
            <span>Copy Summary</span>
          </>
        )}
      </button>
      <button
        type="button"
        onClick={handleExportMarkdown}
        className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl border border-slate-200 bg-white hover:bg-slate-50 text-slate-700 text-xs font-semibold transition-colors"
      >
        <FileDown className="w-3.5 h-3.5 text-slate-500" />
        <span>Markdown</span>
      </button>
    </div>
  );
}
