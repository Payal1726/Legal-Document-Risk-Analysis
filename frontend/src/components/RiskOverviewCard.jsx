import React, { useState } from 'react';
import {
  Flag,
  ShieldCheck,
  ShieldAlert,
  AlertTriangle,
  CheckCircle2,
  Calendar,
  FileText,
  Info,
  ChevronDown,
  ChevronUp,
  Layers,
} from 'lucide-react';
import ExportToolbar from './ExportToolbar';

function RadialGauge({ value, max = 100, color, label, sublabel, badgeText, badgeClass }) {
  const clamped = Math.max(0, Math.min(max, Number(value || 0)));
  const radius = 38;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (clamped / max) * circumference;

  return (
    <div className="flex items-center gap-4">
      <div className="relative w-24 h-24 shrink-0">
        <svg className="w-24 h-24 -rotate-90" viewBox="0 0 96 96">
          <circle cx="48" cy="48" r={radius} stroke="#E2E8F0" strokeWidth="9" fill="none" />
          <circle
            cx="48"
            cy="48"
            r={radius}
            stroke={color}
            strokeWidth="9"
            strokeLinecap="round"
            fill="none"
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            className="transition-all duration-700 ease-out"
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-2xl font-extrabold text-slate-900 leading-none">
            {Math.round(clamped)}
          </span>
          <span className="text-[10px] font-semibold text-slate-400 mt-0.5">/100</span>
        </div>
      </div>

      <div className="min-w-0">
        <div className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">{label}</div>
        <span className={`inline-block mt-1 px-2.5 py-0.5 text-[11px] font-bold rounded-full border ${badgeClass}`}>
          {badgeText}
        </span>
        <p className="text-[11px] text-slate-500 mt-1.5 leading-snug">{sublabel}</p>
      </div>
    </div>
  );
}

export default function RiskOverviewCard({ analysis, onFilterSelect }) {
  const [showFormula, setShowFormula] = useState(false);

  if (!analysis) return null;

  const noRiskCount = analysis.no_risk_count ?? analysis.risk_distribution?.no_risk ?? 0;
  const lowCount = analysis.low_risk_count ?? analysis.risk_distribution?.low ?? 0;
  const medCount = analysis.medium_risk_count ?? analysis.risk_distribution?.medium ?? 0;
  const highCount = analysis.high_risk_count ?? analysis.risk_distribution?.high ?? 0;
  const redCount = analysis.red_flag_count ?? (highCount + medCount);
  const greenCount = analysis.green_flag_count ?? (lowCount + noRiskCount);
  const trustScore = analysis.trust_score ?? 0;
  const tb = analysis.trust_breakdown || {};
  const fb = analysis.formula_breakdown || { p_nc: noRiskCount, p_l: lowCount, p_m: medCount, p_h: highCount, total_clauses: analysis.total_clauses };

  const level = analysis.overall_risk_level;
  const riskColor =
    level === 'High' ? '#DC2626' : level === 'Medium' ? '#D97706' : level === 'Low' ? '#0284C7' : '#16A34A';
  const riskBadgeClass =
    level === 'High'
      ? 'bg-rose-100 text-rose-800 border-rose-300'
      : level === 'Medium'
      ? 'bg-amber-100 text-amber-800 border-amber-300'
      : level === 'Low'
      ? 'bg-sky-100 text-sky-800 border-sky-300'
      : 'bg-emerald-100 text-emerald-800 border-emerald-300';

  const trustColor = trustScore >= 80 ? '#0F766E' : trustScore >= 60 ? '#4F46E5' : '#D97706';
  const trustBadgeText = trustScore >= 80 ? 'HIGH CONFIDENCE' : trustScore >= 60 ? 'MODERATE CONFIDENCE' : 'LIMITED CONFIDENCE';
  const trustBadgeClass =
    trustScore >= 80
      ? 'bg-teal-100 text-teal-800 border-teal-300'
      : trustScore >= 60
      ? 'bg-indigo-100 text-indigo-800 border-indigo-300'
      : 'bg-amber-100 text-amber-800 border-amber-300';

  const formattedDate = new Date(analysis.analyzed_at).toLocaleString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });

  return (
    <div className="space-y-4 animate-fade-in">
      {/* Main Overview Card */}
      <div className="bg-white rounded-3xl border border-slate-200/90 p-6 md:p-7 shadow-sm">
        {/* Document Header Row */}
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4 pb-5 border-b border-slate-100">
          <div className="min-w-0">
            <div className="flex items-center gap-2.5">
              <div className="w-10 h-10 rounded-xl bg-slate-900 text-white flex items-center justify-center shrink-0">
                <FileText className="w-5 h-5" />
              </div>
              <div className="min-w-0">
                <h2 className="text-lg md:text-xl font-extrabold text-slate-900 tracking-tight truncate">
                  {analysis.filename}
                </h2>
                <div className="flex flex-wrap items-center gap-x-3 gap-y-1 mt-0.5 text-[11px] text-slate-500 font-medium">
                  <span className="flex items-center gap-1">
                    <Calendar className="w-3 h-3" />
                    {formattedDate}
                  </span>
                  <span>•</span>
                  <span className="uppercase">{analysis.file_type || 'TXT'}</span>
                  <span>•</span>
                  <span className="flex items-center gap-1">
                    <Layers className="w-3 h-3" />
                    {analysis.page_count || 1} page{(analysis.page_count || 1) === 1 ? '' : 's'}
                  </span>
                  <span>•</span>
                  <span>{analysis.total_clauses} clauses</span>
                  <span>•</span>
                  <span className="text-slate-700 font-semibold">{analysis.extraction_method || 'direct_text'}</span>
                </div>
              </div>
            </div>
          </div>
          <ExportToolbar analysis={analysis} />
        </div>

        {/* Dual Gauges: Risk Score vs Trust Score */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 py-6 border-b border-slate-100">
          <div className="p-4 rounded-2xl bg-slate-50/80 border border-slate-200/80">
            <RadialGauge
              value={analysis.overall_risk_score}
              color={riskColor}
              label="Overall Risk Score"
              badgeText={`${level.toUpperCase()} RISK`}
              badgeClass={riskBadgeClass}
              sublabel="Measures severity of potentially risky clauses. Higher = more risk."
            />
          </div>
          <div className="p-4 rounded-2xl bg-slate-50/80 border border-slate-200/80">
            <RadialGauge
              value={trustScore}
              color={trustColor}
              label="Analysis Trust Score"
              badgeText={trustBadgeText}
              badgeClass={trustBadgeClass}
              sublabel="Measures analysis confidence from extraction, segmentation & evidence."
            />
          </div>
        </div>

        {/* 4-Tier Clickable Severity Breakdown */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mt-5">
          {[
            { key: 'HIGH', label: 'High Risk', weight: '1.00', count: highCount, icon: AlertTriangle, bg: 'bg-rose-50/80 border-rose-200 hover:bg-rose-100/70', text: 'text-rose-700', tag: 'Red Flag' },
            { key: 'MEDIUM', label: 'Medium Risk', weight: '0.67', count: medCount, icon: ShieldAlert, bg: 'bg-amber-50/80 border-amber-200 hover:bg-amber-100/70', text: 'text-amber-700', tag: 'Red Flag' },
            { key: 'LOW', label: 'Low Risk', weight: '0.33', count: lowCount, icon: Info, bg: 'bg-sky-50/80 border-sky-200 hover:bg-sky-100/70', text: 'text-sky-700', tag: 'Minor' },
            { key: 'NO RISK', label: 'No Risk', weight: '0.00', count: noRiskCount, icon: CheckCircle2, bg: 'bg-emerald-50/80 border-emerald-200 hover:bg-emerald-100/70', text: 'text-emerald-700', tag: 'Green Flag' },
          ].map((tile) => {
            const Icon = tile.icon;
            return (
              <button
                key={tile.key}
                type="button"
                onClick={() => onFilterSelect && onFilterSelect(tile.key)}
                className={`text-left rounded-2xl border p-4 transition-all ${tile.bg}`}
              >
                <div className="flex items-center justify-between">
                  <span className={`text-[11px] font-bold uppercase tracking-wider ${tile.text}`}>
                    {tile.label}
                  </span>
                  <Icon className={`w-4 h-4 ${tile.text}`} />
                </div>
                <div className={`text-3xl font-black mt-1.5 ${tile.text}`}>{tile.count}</div>
                <div className="text-[10px] text-slate-600 font-medium mt-0.5">
                  Weight {tile.weight} · {tile.tag}
                </div>
              </button>
            );
          })}
        </div>

        {/* Executive Summary */}
        <div className="mt-5 p-4 rounded-2xl bg-[#0B1220] text-slate-100">
          <div className="flex items-center justify-between gap-2 mb-1">
            <span className="text-[10px] font-bold text-sky-300 uppercase tracking-wider">
              Executive Summary (Preliminary Assessment)
            </span>
            <button
              type="button"
              onClick={() => setShowFormula(!showFormula)}
              className="inline-flex items-center gap-1 text-[11px] font-semibold text-slate-300 hover:text-white transition-colors"
            >
              <span>How scores are calculated</span>
              {showFormula ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
            </button>
          </div>
          <p className="text-sm leading-relaxed text-slate-200">{analysis.executive_summary}</p>

          {showFormula && (
            <div className="mt-4 pt-4 border-t border-slate-700/80 grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
              <div className="p-3 rounded-xl bg-slate-900/90 border border-slate-800">
                <div className="text-[10px] font-bold text-amber-300 uppercase tracking-wider mb-1">
                  Risk Score Formula
                </div>
                <code className="block text-[11px] text-slate-200 font-mono leading-relaxed">
                  round(100 × (0×{fb.p_nc} + 0.33×{fb.p_l} + 0.67×{fb.p_m} + 1×{fb.p_h}) / {fb.total_clauses || 1})
                  {' = '}
                  <strong className="text-white">{Math.round(analysis.overall_risk_score)}/100</strong>
                </code>
                <p className="text-[10px] text-slate-400 mt-1.5">
                  Weighted sum = {fb.weighted_sum ?? 0}. Handles 0 clauses safely without division by zero.
                </p>
              </div>
              <div className="p-3 rounded-xl bg-slate-900/90 border border-slate-800 space-y-1.5">
                <div className="text-[10px] font-bold text-teal-300 uppercase tracking-wider">
                  Trust Score Factors ({Math.round(trustScore)}/100)
                </div>
                {[
                  { name: 'Extraction Quality (30%)', val: tb.extraction_quality ?? 0 },
                  { name: 'Segmentation Clarity (20%)', val: tb.segmentation_clarity ?? 0 },
                  { name: 'Category Specificity (25%)', val: tb.classification_specificity ?? 0 },
                  { name: 'Evidence Coverage (25%)', val: tb.evidence_coverage ?? 0 },
                ].map((f) => (
                  <div key={f.name} className="space-y-0.5">
                    <div className="flex justify-between text-[10px] text-slate-300">
                      <span>{f.name}</span>
                      <span className="font-bold text-white">{Math.round(f.val)}%</span>
                    </div>
                    <div className="h-1.5 rounded-full bg-slate-800 overflow-hidden">
                      <div className="h-full bg-teal-400 rounded-full" style={{ width: `${Math.min(100, f.val)}%` }} />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Red Flags vs Green Flags Side-by-Side Summary */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="bg-white rounded-2xl border border-rose-200/80 p-5 shadow-sm">
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center gap-2">
              <div className="w-7 h-7 rounded-lg bg-rose-100 text-rose-600 flex items-center justify-center">
                <Flag className="w-4 h-4" />
              </div>
              <h3 className="text-sm font-bold text-slate-900">Red Flags ({redCount})</h3>
            </div>
            <button
              type="button"
              onClick={() => onFilterSelect && onFilterSelect('RED')}
              className="text-[11px] font-bold text-rose-700 hover:underline"
            >
              View flagged →
            </button>
          </div>
          {analysis.top_critical_flags && analysis.top_critical_flags.length > 0 ? (
            <div className="flex flex-wrap gap-1.5">
              {analysis.top_critical_flags.map((flag, idx) => (
                <span
                  key={idx}
                  className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[11px] font-semibold bg-rose-50 text-rose-800 border border-rose-200"
                >
                  <AlertTriangle className="w-3 h-3 text-rose-500" />
                  {flag}
                </span>
              ))}
            </div>
          ) : (
            <p className="text-xs text-slate-500">No High or Medium red-flag indicators were triggered.</p>
          )}
        </div>

        <div className="bg-white rounded-2xl border border-emerald-200/80 p-5 shadow-sm">
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center gap-2">
              <div className="w-7 h-7 rounded-lg bg-emerald-100 text-emerald-600 flex items-center justify-center">
                <ShieldCheck className="w-4 h-4" />
              </div>
              <h3 className="text-sm font-bold text-slate-900">Green Flags ({greenCount})</h3>
            </div>
            <button
              type="button"
              onClick={() => onFilterSelect && onFilterSelect('GREEN')}
              className="text-[11px] font-bold text-emerald-700 hover:underline"
            >
              View safe →
            </button>
          </div>
          {analysis.green_flags && analysis.green_flags.length > 0 ? (
            <ul className="space-y-1.5">
              {analysis.green_flags.slice(0, 4).map((note, idx) => (
                <li key={idx} className="flex items-start gap-2 text-xs text-emerald-900">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600 shrink-0 mt-0.5" />
                  <span className="truncate">{note}</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-xs text-slate-500">No low-risk or no-risk clauses identified in this document.</p>
          )}
        </div>
      </div>
    </div>
  );
}
