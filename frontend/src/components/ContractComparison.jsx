import React, { useState } from 'react';
import { GitCompare, ArrowDownRight, ShieldCheck, AlertTriangle, ArrowRight, Sparkles, RefreshCw } from 'lucide-react';
import apiService from '../services/api';

const SAMPLE_ORIGINAL = `EMPLOYMENT AGREEMENT - ORIGINAL DRAFT
1. AT-WILL TERMINATION
Employer may terminate this contract immediately at any time without cause or any severance pay.

2. NON-COMPETE RESTRICTIONS
Employee shall not directly or indirectly work for or invest in any competing company worldwide for 3 years following separation.

3. INTELLECTUAL PROPERTY
All inventions created by Employee, even on personal time and using personal equipment, belong exclusively to Employer.`;

const SAMPLE_REVISED = `EMPLOYMENT AGREEMENT - REVISED NEGOTIATED DRAFT
1. TERMINATION NOTICE & SEVERANCE
Either party may terminate upon thirty (30) days advance written notice. If terminated without Cause, Employee receives 3 months severance pay.

2. LIMITED NON-COMPETE
Employee agrees not to solicit active clients within a 25-mile radius for six (6) months. Becomes void if terminated without Cause.

3. WORK PRODUCT IP
Employer owns only inventions created during working hours directly related to contracted duties. Personal off-hours projects are exempt.`;

export default function ContractComparison() {
  const [docA, setDocA] = useState(SAMPLE_ORIGINAL);
  const [docB, setDocB] = useState(SAMPLE_REVISED);
  const [analysisA, setAnalysisA] = useState(null);
  const [analysisB, setAnalysisB] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleCompare = async () => {
    setLoading(true);
    try {
      const [resA, resB] = await Promise.all([
        apiService.runAnalysis(null, docA, "Original Draft"),
        apiService.runAnalysis(null, docB, "Revised Counter-Draft")
      ]);
      setAnalysisA(resA);
      setAnalysisB(resB);
    } catch (err) {
      console.error('Comparison analysis failed:', err);
    } finally {
      setLoading(false);
    }
  };

  const scoreDiff = analysisA && analysisB ? Math.round(analysisA.overall_risk_score - analysisB.overall_risk_score) : 0;
  const highReduction = analysisA && analysisB ? analysisA.high_risk_count - analysisB.high_risk_count : 0;

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="bg-gradient-to-r from-slate-900 via-indigo-950 to-slate-900 rounded-3xl p-8 text-white shadow-xl">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-indigo-500/20 text-indigo-300 text-xs font-semibold mb-2">
              <GitCompare className="w-3.5 h-3.5" />
              <span>Multi-Document Benchmarking</span>
            </div>
            <h2 className="text-2xl font-bold tracking-tight">Contract Comparison & Risk Delta</h2>
            <p className="text-sm text-slate-300 mt-1 max-w-2xl">
              Compare your initial contract offer against a negotiated draft or counter-proposal to quantify
              exact legal risk reduction.
            </p>
          </div>

          <button
            onClick={handleCompare}
            disabled={loading}
            className="inline-flex items-center space-x-2 px-6 py-3 rounded-2xl bg-indigo-600 hover:bg-indigo-500 text-white font-semibold text-sm transition-all shadow-lg shadow-indigo-900/50 disabled:opacity-50"
          >
            {loading ? (
              <>
                <RefreshCw className="w-4 h-4 animate-spin" />
                <span>Computing Risk Delta...</span>
              </>
            ) : (
              <>
                <GitCompare className="w-4 h-4" />
                <span>Run Comparison Analysis</span>
              </>
            )}
          </button>
        </div>
      </div>

      {/* Delta Results Ribbon */}
      {analysisA && analysisB && (
        <div className="bg-white rounded-3xl border border-slate-200 p-6 shadow-sm">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 text-center">
            {/* Original Score */}
            <div className="p-4 rounded-2xl bg-rose-50/50 border border-rose-100">
              <span className="text-xs font-bold text-rose-800 uppercase tracking-wider">
                Original Draft Risk
              </span>
              <div className="text-3xl font-black text-rose-600 mt-1">
                {Math.round(analysisA.overall_risk_score)}/100
              </div>
              <p className="text-xs text-rose-700 mt-1">
                {analysisA.high_risk_count} High Risk Clauses
              </p>
            </div>

            {/* Risk Reduction Delta */}
            <div className="p-4 rounded-2xl bg-emerald-50 border border-emerald-200 flex flex-col justify-center items-center">
              <div className="inline-flex items-center space-x-1 text-emerald-800 text-xs font-bold uppercase tracking-wider">
                <ArrowDownRight className="w-4 h-4 text-emerald-600" />
                <span>Total Risk Reduction</span>
              </div>
              <div className="text-4xl font-black text-emerald-600 mt-1">
                -{scoreDiff} pts
              </div>
              <p className="text-xs text-emerald-700 mt-1 font-semibold">
                Eliminated {highReduction} severe red flag(s)
              </p>
            </div>

            {/* Revised Score */}
            <div className="p-4 rounded-2xl bg-sky-50/50 border border-sky-100">
              <span className="text-xs font-bold text-sky-800 uppercase tracking-wider">
                Negotiated Draft Risk
              </span>
              <div className="text-3xl font-black text-sky-600 mt-1">
                {Math.round(analysisB.overall_risk_score)}/100
              </div>
              <p className="text-xs text-sky-700 mt-1">
                {analysisB.high_risk_count} High Risk Clauses remaining
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Side-by-Side Input Areas */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Document A */}
        <div className="bg-white rounded-3xl border border-slate-200 p-6 shadow-sm">
          <div className="flex items-center justify-between mb-3">
            <h3 className="font-bold text-slate-900 text-sm flex items-center space-x-2">
              <span className="w-2.5 h-2.5 rounded-full bg-rose-500"></span>
              <span>Draft A: Original / Employer Proposal</span>
            </h3>
            {analysisA && (
              <span className="text-xs font-bold px-2 py-0.5 rounded-full bg-rose-100 text-rose-800">
                {analysisA.overall_risk_level} Risk
              </span>
            )}
          </div>
          <textarea
            rows={12}
            value={docA}
            onChange={(e) => setDocA(e.target.value)}
            className="w-full p-4 font-mono text-xs border border-slate-200 rounded-2xl focus:ring-2 focus:ring-sky-500 focus:outline-none text-slate-800 bg-slate-50/50"
            placeholder="Paste original contract text here..."
          />
        </div>

        {/* Document B */}
        <div className="bg-white rounded-3xl border border-slate-200 p-6 shadow-sm">
          <div className="flex items-center justify-between mb-3">
            <h3 className="font-bold text-slate-900 text-sm flex items-center space-x-2">
              <span className="w-2.5 h-2.5 rounded-full bg-emerald-500"></span>
              <span>Draft B: Negotiated / Counter-Proposal</span>
            </h3>
            {analysisB && (
              <span className="text-xs font-bold px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-800">
                {analysisB.overall_risk_level} Risk
              </span>
            )}
          </div>
          <textarea
            rows={12}
            value={docB}
            onChange={(e) => setDocB(e.target.value)}
            className="w-full p-4 font-mono text-xs border border-slate-200 rounded-2xl focus:ring-2 focus:ring-sky-500 focus:outline-none text-slate-800 bg-slate-50/50"
            placeholder="Paste counter-proposal text here..."
          />
        </div>
      </div>
    </div>
  );
}

