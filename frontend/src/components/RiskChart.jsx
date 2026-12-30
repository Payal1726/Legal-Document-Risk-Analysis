import React from 'react';
import { BarChart2 } from 'lucide-react';

export default function RiskChart({
  categoryDistribution,
  totalClauses,
  highCount = 0,
  medCount = 0,
  lowCount = 0,
  noRiskCount = 0,
}) {
  if (!categoryDistribution || Object.keys(categoryDistribution).length === 0) return null;

  const pct = (n) => (totalClauses > 0 ? Math.round((n / totalClauses) * 100) : 0);
  const highPct = pct(highCount);
  const medPct = pct(medCount);
  const lowPct = pct(lowCount);
  const noRiskPct = pct(noRiskCount);

  const sortedCategories = Object.entries(categoryDistribution).sort((a, b) => b[1] - a[1]);
  const maxCatCount = sortedCategories[0]?.[1] || 1;

  return (
    <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-5 sticky top-20">
      <div className="flex items-center gap-2 pb-3 border-b border-slate-100">
        <BarChart2 className="w-4 h-4 text-slate-800" />
        <h3 className="text-sm font-bold text-slate-900">Severity &amp; Category Breakdown</h3>
      </div>

      {/* 4-tier stacked bar */}
      <div>
        <div className="flex justify-between text-[11px] font-semibold text-slate-600 mb-1.5">
          <span>Clause Distribution</span>
          <span>{totalClauses} Total</span>
        </div>
        <div className="h-3.5 w-full rounded-full bg-slate-100 flex overflow-hidden">
          {highPct > 0 && <div style={{ width: `${highPct}%` }} className="bg-rose-500 h-full" title={`High: ${highCount}`} />}
          {medPct > 0 && <div style={{ width: `${medPct}%` }} className="bg-amber-400 h-full" title={`Medium: ${medCount}`} />}
          {lowPct > 0 && <div style={{ width: `${lowPct}%` }} className="bg-sky-500 h-full" title={`Low: ${lowCount}`} />}
          {noRiskPct > 0 && <div style={{ width: `${noRiskPct}%` }} className="bg-emerald-500 h-full" title={`No Risk: ${noRiskCount}`} />}
        </div>
        <div className="grid grid-cols-2 gap-1.5 mt-3 text-[11px] font-medium text-slate-600">
          <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-full bg-rose-500" />High: {highCount} ({highPct}%)</span>
          <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-full bg-amber-400" />Medium: {medCount} ({medPct}%)</span>
          <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-full bg-sky-500" />Low: {lowCount} ({lowPct}%)</span>
          <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-full bg-emerald-500" />No Risk: {noRiskCount} ({noRiskPct}%)</span>
        </div>
      </div>

      {/* Category Distribution Bars */}
      <div className="pt-3 border-t border-slate-100">
        <div className="text-[10px] font-bold text-slate-400 uppercase tracking-wider mb-3">
          Clauses by Category
        </div>
        <div className="space-y-2.5">
          {sortedCategories.map(([cat, count]) => (
            <div key={cat} className="space-y-1">
              <div className="flex items-center justify-between text-[11px]">
                <span className="text-slate-700 font-medium truncate max-w-[200px]">{cat}</span>
                <span className="font-bold text-slate-900">{count}</span>
              </div>
              <div className="h-1.5 rounded-full bg-slate-100 overflow-hidden">
                <div
                  className="h-full rounded-full bg-slate-800"
                  style={{ width: `${Math.max(10, Math.round((count / maxCatCount) * 100))}%` }}
                />
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
