import React from 'react';
import { CheckCircle2, AlertTriangle, HelpCircle, XCircle, FileCheck, Info } from 'lucide-react';

const STANDARD_CLAUSE_SPECS = [
  { category: 'Termination & Notice', match: ['termination'], description: 'Notice periods, grounds for discharge, and severance terms.', importance: 'Critical' },
  { category: 'Employment Bond & Lock-in', match: ['employment bond', 'lock-in'], description: 'Service commitment periods and early-exit penalty conditions.', importance: 'Critical' },
  { category: 'Non-Compete', match: ['non-compete'], description: 'Post-employment competitive restrictions and geographic limits.', importance: 'High' },
  { category: 'Intellectual Property', match: ['intellectual property'], description: 'Ownership of work product, off-hours creations, and content licenses.', importance: 'Critical' },
  { category: 'Compensation & Deductions', match: ['compensation', 'clawback'], description: 'Salary payment schedules, deductions, and final settlement.', importance: 'High' },
  { category: 'Indemnification', match: ['indemnification'], description: 'Allocation of third-party litigation costs and legal fees.', importance: 'High' },
  { category: 'Limitation of Liability', match: ['liability'], description: 'Caps on damages and direct/consequential losses.', importance: 'High' },
  { category: 'Confidentiality & NDA', match: ['confidentiality'], description: 'Protection of business secrets with reasonable sunset terms.', importance: 'Medium' },
  { category: 'Unilateral Modification', match: ['unilateral modification'], description: 'Whether terms or pay can be amended without mutual consent.', importance: 'Medium' },
  { category: 'Data Privacy & Retention', match: ['data privacy'], description: 'Third-party sharing, user consent, and post-deletion retention.', importance: 'High' },
  { category: 'Payments, Refunds & Renewal', match: ['payment', 'refund'], description: 'Refund eligibility and auto-renewal confirmation.', importance: 'Medium' },
  { category: 'Dispute Resolution & Arbitration', match: ['dispute', 'arbitration'], description: 'Governing law, venue, jury waiver, and arbitration terms.', importance: 'Medium' },
];

export default function RiskChecklistMatrix({ clauses }) {
  if (!clauses || clauses.length === 0) {
    return (
      <div className="bg-white rounded-3xl border border-slate-200 p-12 text-center shadow-sm">
        <FileCheck className="w-12 h-12 text-slate-300 mx-auto mb-3" />
        <h3 className="text-base font-bold text-slate-800">No Document Audited Yet</h3>
        <p className="text-xs text-slate-500 mt-1">
          Analyze a document in the &ldquo;Document Audit&rdquo; tab to view its Clause Matrix checklist.
        </p>
      </div>
    );
  }

  const matrixItems = STANDARD_CLAUSE_SPECS.map((spec) => {
    const matched = clauses.filter((c) => {
      const cat = (c.clause_category || '').toLowerCase();
      return spec.match.some((m) => cat.includes(m));
    });

    let status = 'missing';
    let topClause = null;
    if (matched.length > 0) {
      topClause = [...matched].sort((a, b) => (b.risk_score || 0) - (a.risk_score || 0))[0];
      if (matched.some((c) => c.risk_level === 'High')) status = 'high';
      else if (matched.some((c) => c.risk_level === 'Medium')) status = 'medium';
      else if (matched.some((c) => c.risk_level === 'Low')) status = 'low';
      else status = 'safe';
    }
    return { ...spec, status, topClause };
  });

  return (
    <div className="bg-white rounded-3xl border border-slate-200 p-6 md:p-8 shadow-sm space-y-5 animate-fade-in">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-5 border-b border-slate-100">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-slate-900 text-white flex items-center justify-center">
            <FileCheck className="w-5 h-5" />
          </div>
          <div>
            <h2 className="text-xl font-bold text-slate-900 tracking-tight">Clause Checklist Matrix</h2>
            <p className="text-xs text-slate-500">
              Checks whether critical legal provisions are balanced, risky, or absent.
            </p>
          </div>
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead>
            <tr className="border-b border-slate-200 text-[11px] font-bold text-slate-400 uppercase tracking-wider">
              <th className="pb-3 pl-2">Provision</th>
              <th className="pb-3">Priority</th>
              <th className="pb-3">Status</th>
              <th className="pb-3 pr-2">Evaluation &amp; Location</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {matrixItems.map((item) => (
              <tr key={item.category} className="hover:bg-slate-50/70 transition-colors">
                <td className="py-3.5 pl-2">
                  <div className="font-bold text-slate-900 text-xs">{item.category}</div>
                  <div className="text-[11px] text-slate-500 mt-0.5">{item.description}</div>
                </td>
                <td className="py-3.5">
                  <span className={`inline-block px-2 py-0.5 rounded-full text-[10px] font-bold ${
                    item.importance === 'Critical' ? 'bg-purple-100 text-purple-800' : 'bg-slate-100 text-slate-700'
                  }`}>
                    {item.importance}
                  </span>
                </td>
                <td className="py-3.5 whitespace-nowrap">
                  {item.status === 'high' && (
                    <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-rose-100 text-rose-800 border border-rose-200">
                      <AlertTriangle className="w-3 h-3" /> High Risk
                    </span>
                  )}
                  {item.status === 'medium' && (
                    <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-amber-100 text-amber-800 border border-amber-200">
                      <HelpCircle className="w-3 h-3" /> Medium Risk
                    </span>
                  )}
                  {item.status === 'low' && (
                    <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-sky-100 text-sky-800 border border-sky-200">
                      <Info className="w-3 h-3" /> Low Risk
                    </span>
                  )}
                  {item.status === 'safe' && (
                    <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-emerald-100 text-emerald-800 border border-emerald-200">
                      <CheckCircle2 className="w-3 h-3" /> No Risk
                    </span>
                  )}
                  {item.status === 'missing' && (
                    <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-slate-100 text-slate-500 border border-slate-200">
                      <XCircle className="w-3 h-3" /> Not Found
                    </span>
                  )}
                </td>
                <td className="py-3.5 pr-2 text-xs text-slate-600 max-w-sm">
                  {item.topClause ? (
                    <>
                      <span className="font-semibold text-slate-800">{item.topClause.location}: </span>
                      {item.topClause.risk_reasons?.[0] || item.topClause.plain_english}
                    </>
                  ) : (
                    <span className="text-slate-400 italic">Not explicitly detected in uploaded text.</span>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
