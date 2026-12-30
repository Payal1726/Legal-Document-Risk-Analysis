import React from 'react';
import { History, FileText, Download } from 'lucide-react';
import apiService from '../services/api';

const BADGE_CLASS = {
  High: 'bg-rose-100 text-rose-800 border-rose-200',
  Medium: 'bg-amber-100 text-amber-800 border-amber-200',
  Low: 'bg-sky-100 text-sky-800 border-sky-200',
  'No Risk': 'bg-emerald-100 text-emerald-800 border-emerald-200',
};

export default function HistoryList({ history, onSelectAnalysis, onRefresh }) {
  if (!history || history.length === 0) {
    return (
      <div className="bg-white rounded-3xl border border-slate-200 p-12 text-center max-w-2xl mx-auto shadow-sm">
        <div className="w-12 h-12 rounded-2xl bg-slate-100 flex items-center justify-center text-slate-400 mx-auto mb-3">
          <History className="w-6 h-6" />
        </div>
        <h3 className="text-base font-bold text-slate-800">No Prior Analyses Recorded</h3>
        <p className="text-xs text-slate-500 mt-1 max-w-sm mx-auto">
          Audit a contract or webpage Terms of Service to build your persistent audit history in MongoDB.
        </p>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-3xl border border-slate-200 p-6 md:p-8 shadow-sm animate-fade-in">
      <div className="flex items-center justify-between pb-4 border-b border-slate-100 mb-5">
        <div className="flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-xl bg-slate-900 flex items-center justify-center text-white">
            <History className="w-4 h-4" />
          </div>
          <div>
            <h3 className="text-lg font-bold text-slate-900">Audit History</h3>
            <p className="text-xs text-slate-500">Stored in MongoDB · {history.length} recent records</p>
          </div>
        </div>
        <button
          onClick={onRefresh}
          className="px-3.5 py-1.5 rounded-xl border border-slate-200 text-xs font-semibold text-slate-700 hover:bg-slate-50 transition-colors"
        >
          Refresh
        </button>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead>
            <tr className="border-b border-slate-200 text-[11px] font-bold text-slate-400 uppercase tracking-wider">
              <th className="pb-3 pl-2">Document / Policy</th>
              <th className="pb-3">Risk Level</th>
              <th className="pb-3">Risk Score</th>
              <th className="pb-3">Trust Score</th>
              <th className="pb-3">Clauses</th>
              <th className="pb-3">Analyzed</th>
              <th className="pb-3 text-right pr-2">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {history.map((item) => {
              const badge = BADGE_CLASS[item.overall_risk_level] || BADGE_CLASS.Low;
              const dateStr = item.analyzed_at
                ? new Date(item.analyzed_at).toLocaleDateString('en-US', {
                    month: 'short',
                    day: 'numeric',
                    hour: '2-digit',
                    minute: '2-digit',
                  })
                : 'Recent';

              return (
                <tr key={item.id} className="hover:bg-slate-50/70 transition-colors group">
                  <td className="py-3.5 pl-2">
                    <div className="flex items-center gap-2">
                      <FileText className="w-4 h-4 text-slate-400 group-hover:text-sky-600 shrink-0" />
                      <div className="min-w-0">
                        <div className="font-semibold text-slate-900 text-xs truncate max-w-xs">
                          {item.filename || 'Legal Document'}
                        </div>
                        <div className="text-[10px] text-slate-400 capitalize">
                          {(item.source || 'document').replace('_', ' ')}
                        </div>
                      </div>
                    </div>
                  </td>
                  <td className="py-3.5">
                    <span className={`inline-flex px-2.5 py-0.5 rounded-full text-[11px] font-bold border ${badge}`}>
                      {(item.overall_risk_level || 'Low').toUpperCase()}
                    </span>
                  </td>
                  <td className="py-3.5 text-xs font-extrabold text-slate-900">
                    {Math.round(item.overall_risk_score || 0)}/100
                  </td>
                  <td className="py-3.5 text-xs font-semibold text-teal-700">
                    {item.trust_score ? `${Math.round(item.trust_score)}/100` : '—'}
                  </td>
                  <td className="py-3.5 text-xs text-slate-600">{item.total_clauses || 0}</td>
                  <td className="py-3.5 text-xs text-slate-500 whitespace-nowrap">{dateStr}</td>
                  <td className="py-3.5 text-right pr-2">
                    <div className="inline-flex items-center gap-1.5">
                      <button
                        onClick={() => onSelectAnalysis(item.id)}
                        className="px-2.5 py-1 rounded-lg bg-slate-900 hover:bg-slate-800 text-white text-[11px] font-semibold transition-colors"
                      >
                        Open
                      </button>
                      <button
                        onClick={() => window.open(apiService.getPdfReportUrl(item.id), '_blank')}
                        className="p-1.5 rounded-lg border border-slate-200 text-slate-500 hover:text-slate-900 hover:bg-slate-100 transition-colors"
                        title="Download PDF Report"
                      >
                        <Download className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
