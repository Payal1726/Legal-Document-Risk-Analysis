import React, { useState, useMemo, useEffect } from 'react';
import ClauseCard from './ClauseCard';
import { Search, ShieldAlert } from 'lucide-react';

export default function ClauseList({
  clauses,
  highCount = 0,
  medCount = 0,
  lowCount = 0,
  noRiskCount = 0,
  externalFilter = null,
}) {
  const [selectedRisk, setSelectedRisk] = useState('ALL');
  const [selectedCategory, setSelectedCategory] = useState('ALL');
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    if (externalFilter) {
      setSelectedRisk(externalFilter);
    }
  }, [externalFilter]);

  const categories = useMemo(() => {
    if (!clauses) return [];
    return Array.from(new Set(clauses.map((c) => c.clause_category))).sort();
  }, [clauses]);

  const filteredClauses = useMemo(() => {
    if (!clauses) return [];
    return clauses.filter((clause) => {
      const lvl = (clause.risk_level || '').toUpperCase();
      if (selectedRisk === 'RED' && !['HIGH', 'MEDIUM'].includes(lvl)) return false;
      if (selectedRisk === 'GREEN' && !['LOW', 'NO RISK'].includes(lvl)) return false;
      if (
        !['ALL', 'RED', 'GREEN'].includes(selectedRisk) &&
        lvl !== selectedRisk
      ) {
        return false;
      }
      if (selectedCategory !== 'ALL' && clause.clause_category !== selectedCategory) {
        return false;
      }
      if (searchTerm.trim()) {
        const q = searchTerm.toLowerCase();
        const hay = [
          clause.title,
          clause.original_text,
          clause.plain_english,
          clause.clause_category,
          clause.evidence_excerpt,
          clause.location,
        ]
          .filter(Boolean)
          .join(' ')
          .toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
  }, [clauses, selectedRisk, selectedCategory, searchTerm]);

  const redCount = highCount + medCount;
  const greenCount = lowCount + noRiskCount;

  const filterButtons = [
    { key: 'ALL', label: `All (${clauses.length})`, active: 'bg-slate-900 text-white', idle: 'bg-slate-100 text-slate-700 hover:bg-slate-200' },
    { key: 'RED', label: `Red Flags (${redCount})`, active: 'bg-rose-700 text-white', idle: 'bg-rose-50 text-rose-800 border border-rose-200 hover:bg-rose-100' },
    { key: 'GREEN', label: `Green Flags (${greenCount})`, active: 'bg-emerald-700 text-white', idle: 'bg-emerald-50 text-emerald-800 border border-emerald-200 hover:bg-emerald-100' },
    { key: 'HIGH', label: `High (${highCount})`, active: 'bg-rose-600 text-white', idle: 'bg-white text-rose-700 border border-rose-200 hover:bg-rose-50' },
    { key: 'MEDIUM', label: `Medium (${medCount})`, active: 'bg-amber-500 text-white', idle: 'bg-white text-amber-700 border border-amber-200 hover:bg-amber-50' },
    { key: 'LOW', label: `Low (${lowCount})`, active: 'bg-sky-600 text-white', idle: 'bg-white text-sky-700 border border-sky-200 hover:bg-sky-50' },
    { key: 'NO RISK', label: `No Risk (${noRiskCount})`, active: 'bg-emerald-600 text-white', idle: 'bg-white text-emerald-700 border border-emerald-200 hover:bg-emerald-50' },
  ];

  return (
    <div className="space-y-4">
      <div className="bg-white rounded-2xl border border-slate-200 p-4 shadow-sm space-y-3">
        <div className="flex flex-wrap items-center gap-1.5">
          {filterButtons.map((btn) => (
            <button
              key={btn.key}
              type="button"
              onClick={() => setSelectedRisk(btn.key)}
              className={`px-3 py-1.5 rounded-xl text-[11px] font-bold transition-colors ${
                selectedRisk === btn.key ? btn.active : btn.idle
              }`}
            >
              {btn.label}
            </button>
          ))}
        </div>

        <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-2 pt-2 border-t border-slate-100">
          <select
            value={selectedCategory}
            onChange={(e) => setSelectedCategory(e.target.value)}
            className="sm:w-56 px-3 py-2 text-xs font-medium border border-slate-200 rounded-xl bg-slate-50 text-slate-700 focus:outline-none focus:ring-2 focus:ring-sky-500"
          >
            <option value="ALL">All Clause Categories</option>
            {categories.map((cat) => (
              <option key={cat} value={cat}>{cat}</option>
            ))}
          </select>

          <div className="relative flex-1">
            <Search className="w-3.5 h-3.5 absolute left-3 top-2.5 text-slate-400" />
            <input
              type="text"
              placeholder="Search clauses, evidence quotes, or keywords..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full pl-8 pr-3 py-2 text-xs border border-slate-200 rounded-xl bg-slate-50 focus:bg-white focus:outline-none focus:ring-2 focus:ring-sky-500 text-slate-800"
            />
          </div>
        </div>
      </div>

      {filteredClauses.length > 0 ? (
        <div className="space-y-3.5">
          {filteredClauses.map((clause) => (
            <ClauseCard key={clause.id} clause={clause} />
          ))}
        </div>
      ) : (
        <div className="bg-white rounded-2xl border border-slate-200 p-12 text-center">
          <ShieldAlert className="w-10 h-10 text-slate-300 mx-auto mb-2" />
          <h4 className="text-sm font-bold text-slate-700">No Clauses Match These Filters</h4>
          <p className="text-xs text-slate-500 mt-1">
            Reset filters or try another category/search keyword.
          </p>
          <button
            type="button"
            onClick={() => {
              setSelectedRisk('ALL');
              setSelectedCategory('ALL');
              setSearchTerm('');
            }}
            className="mt-3 px-4 py-1.5 rounded-xl text-xs font-semibold bg-slate-900 text-white hover:bg-slate-800 transition-colors"
          >
            Reset Filters
          </button>
        </div>
      )}
    </div>
  );
}
