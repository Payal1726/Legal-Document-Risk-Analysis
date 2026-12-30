import React, { useState } from 'react';
import {
  AlertTriangle,
  ShieldCheck,
  ShieldAlert,
  Info,
  Sparkles,
  CheckCircle2,
  Copy,
  Check,
  FileText,
  GitCompare,
  MapPin,
  Quote,
  Flag,
} from 'lucide-react';

const LEVEL_STYLES = {
  High: {
    border: 'border-rose-200 hover:border-rose-300',
    accent: 'bg-rose-500',
    iconBg: 'bg-rose-50 text-rose-600',
    badge: 'bg-rose-100 text-rose-800 border-rose-300',
    Icon: AlertTriangle,
  },
  Medium: {
    border: 'border-amber-200 hover:border-amber-300',
    accent: 'bg-amber-500',
    iconBg: 'bg-amber-50 text-amber-600',
    badge: 'bg-amber-100 text-amber-800 border-amber-300',
    Icon: ShieldAlert,
  },
  Low: {
    border: 'border-sky-200 hover:border-sky-300',
    accent: 'bg-sky-500',
    iconBg: 'bg-sky-50 text-sky-600',
    badge: 'bg-sky-100 text-sky-800 border-sky-300',
    Icon: Info,
  },
  'No Risk': {
    border: 'border-emerald-200 hover:border-emerald-300',
    accent: 'bg-emerald-500',
    iconBg: 'bg-emerald-50 text-emerald-600',
    badge: 'bg-emerald-100 text-emerald-800 border-emerald-300',
    Icon: ShieldCheck,
  },
};

export default function ClauseCard({ clause }) {
  const [activeTab, setActiveTab] = useState('analysis');
  const [copied, setCopied] = useState(false);

  const style = LEVEL_STYLES[clause.risk_level] || LEVEL_STYLES.Low;
  const Icon = style.Icon;
  const isRed = clause.flag_type === 'red' || clause.risk_level === 'High' || clause.risk_level === 'Medium';

  const handleCopyCounter = () => {
    if (clause.counter_proposal) {
      navigator.clipboard.writeText(clause.counter_proposal);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <article className={`relative overflow-hidden bg-white rounded-2xl border ${style.border} shadow-sm transition-all hover:shadow-md`}>
      {/* Left Severity Accent Bar */}
      <div className={`absolute left-0 top-0 bottom-0 w-1 ${style.accent}`} />

      <div className="p-5 pl-6">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-3 pb-3.5 border-b border-slate-100">
          <div className="flex items-start gap-3 min-w-0">
            <div className={`w-9 h-9 rounded-xl flex items-center justify-center shrink-0 ${style.iconBg}`}>
              <Icon className="w-4 h-4" />
            </div>
            <div className="min-w-0">
              <h3 className="text-[15px] font-bold text-slate-900 tracking-tight leading-snug">
                {clause.title}
              </h3>
              <div className="flex flex-wrap items-center gap-1.5 mt-1.5">
                <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md bg-slate-100 text-slate-700 text-[11px] font-semibold">
                  {clause.clause_category}
                </span>
                <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md bg-slate-50 border border-slate-200 text-slate-600 text-[11px] font-medium">
                  <MapPin className="w-3 h-3 text-slate-400" />
                  {clause.location || `Clause ${clause.clause_number || ''}`}
                </span>
                {clause.classification_confidence && (
                  <span className="text-[10px] text-slate-400 font-medium">
                    {Math.round(clause.classification_confidence * 100)}% match
                  </span>
                )}
              </div>
            </div>
          </div>

          <div className="flex flex-wrap sm:flex-col items-end gap-1.5 shrink-0">
            <span className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-bold border ${style.badge}`}>
              {clause.risk_level.toUpperCase()} · {Math.round(clause.risk_score)}/100
            </span>
            <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold ${
              isRed ? 'bg-rose-50 text-rose-700' : 'bg-emerald-50 text-emerald-700'
            }`}>
              <Flag className="w-2.5 h-2.5" />
              {isRed ? 'Red Flag' : 'Green Flag'}
            </span>
          </div>
        </div>

        {/* Sub-view Tabs */}
        <div className="flex flex-wrap items-center gap-1 mt-3.5 p-1 rounded-xl bg-slate-100/80 w-fit">
          <button
            type="button"
            onClick={() => setActiveTab('analysis')}
            className={`flex items-center gap-1.5 px-3 py-1 rounded-lg text-[11px] font-semibold transition-all ${
              activeTab === 'analysis' ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            <Sparkles className="w-3.5 h-3.5 text-sky-600" />
            <span>Evidence &amp; Analysis</span>
          </button>
          <button
            type="button"
            onClick={() => setActiveTab('counter')}
            className={`flex items-center gap-1.5 px-3 py-1 rounded-lg text-[11px] font-semibold transition-all ${
              activeTab === 'counter' ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            <GitCompare className="w-3.5 h-3.5 text-indigo-600" />
            <span>Redline Counter-Clause</span>
          </button>
          <button
            type="button"
            onClick={() => setActiveTab('original')}
            className={`flex items-center gap-1.5 px-3 py-1 rounded-lg text-[11px] font-semibold transition-all ${
              activeTab === 'original' ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            <FileText className="w-3.5 h-3.5 text-slate-500" />
            <span>Full Text</span>
          </button>
        </div>

        {/* Tab 1: Evidence & Explanation */}
        {activeTab === 'analysis' && (
          <div className="mt-4 space-y-3">
            {/* Extracted Evidence Quote */}
            {clause.evidence_excerpt && (
              <div className={`p-3.5 rounded-xl border-l-4 ${
                isRed ? 'bg-rose-50/50 border-rose-400' : 'bg-emerald-50/50 border-emerald-400'
              }`}>
                <div className="flex items-center gap-1.5 text-[10px] font-bold text-slate-500 uppercase tracking-wider mb-1">
                  <Quote className="w-3 h-3" />
                  <span>Extracted Evidence ({clause.location || `Clause ${clause.clause_number || ''}`})</span>
                </div>
                <p className="text-[13px] font-legal italic text-slate-800 leading-relaxed">
                  &ldquo;{clause.evidence_excerpt}&rdquo;
                </p>
              </div>
            )}

            {/* Plain-English Summary */}
            <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-200/80">
              <div className="text-[10px] font-bold text-slate-500 uppercase tracking-wider mb-1">
                Plain-English Explanation
              </div>
              <p className="text-[13px] text-slate-800 leading-relaxed">{clause.plain_english}</p>
            </div>

            {/* Detected Tags & Reasons */}
            {clause.risk_reasons && clause.risk_reasons.length > 0 && (
              <div className={`p-3.5 rounded-xl border ${
                isRed ? 'bg-white border-rose-100' : 'bg-white border-emerald-100'
              }`}>
                <div className={`text-[10px] font-bold uppercase tracking-wider mb-1.5 ${
                  isRed ? 'text-rose-700' : 'text-emerald-700'
                }`}>
                  {isRed ? 'Why This Clause Was Flagged' : 'Why This Looks Acceptable'}
                </div>
                {clause.detected_flags && clause.detected_flags.length > 0 && (
                  <div className="flex flex-wrap gap-1 mb-2">
                    {clause.detected_flags.map((tag, i) => (
                      <span key={i} className="px-2 py-0.5 rounded bg-rose-50 text-rose-700 border border-rose-200 text-[10px] font-semibold">
                        {tag}
                      </span>
                    ))}
                  </div>
                )}
                <ul className="space-y-1">
                  {clause.risk_reasons.map((r, i) => (
                    <li key={i} className="flex items-start gap-2 text-xs text-slate-700">
                      <span className={`mt-0.5 font-bold ${isRed ? 'text-rose-500' : 'text-emerald-600'}`}>•</span>
                      <span>{r}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Recommendations */}
            {clause.recommendations && clause.recommendations.length > 0 && (
              <div className="p-3.5 rounded-xl bg-sky-50/50 border border-sky-100">
                <div className="flex items-center gap-1.5 text-[10px] font-bold text-sky-900 uppercase tracking-wider mb-1.5">
                  <CheckCircle2 className="w-3.5 h-3.5 text-sky-600" />
                  <span>Recommended Next Steps</span>
                </div>
                <ul className="space-y-1">
                  {clause.recommendations.map((rec, i) => (
                    <li key={i} className="flex items-start gap-2 text-xs text-slate-800">
                      <span className="text-sky-600 font-bold mt-0.5">✓</span>
                      <span>{rec}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {isRed && clause.legal_caveat && (
              <p className="text-[10px] text-slate-400 italic">{clause.legal_caveat}</p>
            )}
          </div>
        )}

        {/* Tab 2: Redline Counter-Proposal */}
        {activeTab === 'counter' && (
          <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-3">
            <div className="p-4 rounded-xl bg-rose-50/40 border border-rose-200/70">
              <div className="flex items-center justify-between mb-2">
                <span className="text-[10px] font-bold text-rose-800 uppercase tracking-wider">
                  Original Wording
                </span>
                <span className="text-[10px] font-bold text-rose-700 bg-rose-100 px-2 py-0.5 rounded-full">
                  {clause.risk_level}
                </span>
              </div>
              <p className="text-xs font-mono text-slate-700 leading-relaxed bg-white/80 p-3 rounded-lg border border-rose-100 max-h-48 overflow-y-auto">
                {clause.original_text}
              </p>
            </div>
            <div className="p-4 rounded-xl bg-indigo-50/40 border border-indigo-200/70 flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-[10px] font-bold text-indigo-900 uppercase tracking-wider">
                    Suggested Balanced Alternative
                  </span>
                  <span className="text-[10px] font-bold text-emerald-700 bg-emerald-100 px-2 py-0.5 rounded-full">
                    Balanced
                  </span>
                </div>
                <p className="text-xs font-legal italic text-slate-800 leading-relaxed bg-white p-3 rounded-lg border border-indigo-100 max-h-48 overflow-y-auto">
                  {clause.counter_proposal || '"Consider requesting mutual notice and capped liability language."'}
                </p>
              </div>
              <div className="mt-3 flex justify-end">
                <button
                  type="button"
                  onClick={handleCopyCounter}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-white text-[11px] font-semibold transition-colors"
                >
                  {copied ? (
                    <>
                      <Check className="w-3.5 h-3.5 text-emerald-400" />
                      <span>Copied!</span>
                    </>
                  ) : (
                    <>
                      <Copy className="w-3.5 h-3.5" />
                      <span>Copy Counter-Clause</span>
                    </>
                  )}
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Tab 3: Full Source Text */}
        {activeTab === 'original' && (
          <div className="mt-4 p-4 rounded-xl bg-slate-50 border border-slate-200">
            <div className="text-[10px] font-bold text-slate-500 uppercase tracking-wider mb-1.5">
              Verbatim Source Clause · {clause.location}
            </div>
            <pre className="text-xs font-mono text-slate-800 whitespace-pre-wrap leading-relaxed bg-white p-3 rounded-lg border border-slate-200 max-h-64 overflow-y-auto">
              {clause.original_text}
            </pre>
          </div>
        )}
      </div>
    </article>
  );
}
