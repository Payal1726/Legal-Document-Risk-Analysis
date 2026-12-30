import React, { useState, useEffect, useRef } from 'react';
import Navbar from './components/Navbar';
import FileUpload from './components/FileUpload';
import TextInputModal from './components/TextInputModal';
import AuthModal from './components/AuthModal';
import RiskOverviewCard from './components/RiskOverviewCard';
import RiskChart from './components/RiskChart';
import ClauseList from './components/ClauseList';
import HistoryList from './components/HistoryList';
import ContractComparison from './components/ContractComparison';
import RiskChecklistMatrix from './components/RiskChecklistMatrix';
import apiService from './services/api';
import { ArrowLeft, RefreshCw, AlertCircle, CheckCircle2, FileCheck } from 'lucide-react';

export default function App() {
  const [activeTab, setActiveTab] = useState('analyze');
  const [backendHealthy, setBackendHealthy] = useState(false);
  const [ocrAvailable, setOcrAvailable] = useState(false);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [currentAnalysis, setCurrentAnalysis] = useState(null);
  const [history, setHistory] = useState([]);
  const [isPasteModalOpen, setIsPasteModalOpen] = useState(false);
  const [isAuthModalOpen, setIsAuthModalOpen] = useState(false);
  const [user, setUser] = useState(null);
  const [errorMessage, setErrorMessage] = useState('');
  const [successNotice, setSuccessNotice] = useState('');
  const [externalFilter, setExternalFilter] = useState(null);
  const clauseSectionRef = useRef(null);

  useEffect(() => {
    const savedUser = apiService.getCurrentUser();
    if (savedUser) setUser(savedUser);
    checkHealth();
    loadHistory();
    const interval = setInterval(checkHealth, 15000);
    return () => clearInterval(interval);
  }, []);

  const checkHealth = async () => {
    try {
      const h = await apiService.checkHealth();
      setBackendHealthy(true);
      setOcrAvailable(Boolean(h.ocr_available));
    } catch {
      setBackendHealthy(false);
    }
  };

  const loadHistory = async () => {
    try {
      const data = await apiService.getHistory();
      setHistory(data);
    } catch (err) {
      console.error('Failed to load history:', err);
    }
  };

  const handleAuthSuccess = (authenticatedUser) => {
    setUser(authenticatedUser);
    setSuccessNotice(`Signed in as ${authenticatedUser.full_name || authenticatedUser.username}.`);
    setTimeout(() => setSuccessNotice(''), 4000);
  };

  const handleLogout = () => {
    apiService.logout();
    setUser(null);
    setSuccessNotice('Signed out successfully.');
    setTimeout(() => setSuccessNotice(''), 3000);
  };

  const handleUploadFile = async (file) => {
    setIsAnalyzing(true);
    setErrorMessage('');
    setExternalFilter('ALL');
    try {
      const uploadRes = await apiService.uploadFile(file);
      // Pass document_id so backend uses stored marked text for accurate page tracking
      const analysisRes = await apiService.runAnalysis(
        uploadRes.document_id,
        uploadRes.extracted_text,
        uploadRes.filename
      );
      setCurrentAnalysis(analysisRes);
      loadHistory();
    } catch (err) {
      const msg = err.response?.data?.detail || err.message || 'Analysis failed. Please check the file format.';
      setErrorMessage(msg);
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleAnalyzeText = async (text, title = 'Legal Document') => {
    setIsAnalyzing(true);
    setErrorMessage('');
    setIsPasteModalOpen(false);
    setExternalFilter('ALL');
    try {
      const uploadRes = await apiService.uploadRawText(title, text);
      const analysisRes = await apiService.runAnalysis(
        uploadRes.document_id,
        text,
        uploadRes.filename
      );
      setCurrentAnalysis(analysisRes);
      loadHistory();
    } catch (err) {
      const msg = err.response?.data?.detail || err.message || 'Analysis failed.';
      setErrorMessage(msg);
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleSelectAnalysis = async (analysisId) => {
    setIsAnalyzing(true);
    setErrorMessage('');
    setExternalFilter('ALL');
    try {
      const data = await apiService.getAnalysis(analysisId);
      setCurrentAnalysis(data);
      setActiveTab('analyze');
    } catch {
      setErrorMessage('Could not load analysis details.');
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleFilterSelect = (filterKey) => {
    setExternalFilter(filterKey);
    clauseSectionRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  };

  return (
    <div className="min-h-screen bg-[#F4F6FA] flex flex-col text-slate-900 antialiased selection:bg-sky-100 selection:text-sky-900">
      <Navbar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        backendHealthy={backendHealthy}
        ocrAvailable={ocrAvailable}
        user={user}
        onOpenAuth={() => setIsAuthModalOpen(true)}
        onLogout={handleLogout}
      />

      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-7">
        {successNotice && (
          <div className="mb-5 p-3.5 bg-emerald-50 border border-emerald-200 rounded-2xl text-emerald-900 text-xs flex items-center justify-between shadow-sm animate-fade-in">
            <div className="flex items-center gap-2 font-semibold">
              <CheckCircle2 className="w-4 h-4 text-emerald-600" />
              <span>{successNotice}</span>
            </div>
            <button onClick={() => setSuccessNotice('')} className="text-emerald-700 font-semibold hover:underline">
              Dismiss
            </button>
          </div>
        )}

        {errorMessage && (
          <div className="mb-5 p-4 bg-rose-50 border border-rose-200 rounded-2xl text-rose-900 text-xs flex items-start justify-between gap-3 shadow-sm">
            <div className="flex items-start gap-2 font-medium">
              <AlertCircle className="w-4 h-4 shrink-0 text-rose-600 mt-0.5" />
              <span>{errorMessage}</span>
            </div>
            <button onClick={() => setErrorMessage('')} className="font-bold text-rose-700 hover:underline shrink-0">
              Dismiss
            </button>
          </div>
        )}

        {activeTab === 'analyze' && (
          <div className="space-y-6">
            {!currentAnalysis ? (
              <FileUpload
                onUploadFile={handleUploadFile}
                onAnalyzeText={handleAnalyzeText}
                isAnalyzing={isAnalyzing}
                onOpenPasteModal={() => setIsPasteModalOpen(true)}
                ocrAvailable={ocrAvailable}
              />
            ) : (
              <div className="space-y-6">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <button
                    onClick={() => setCurrentAnalysis(null)}
                    className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl border border-slate-200 bg-white hover:bg-slate-50 text-slate-800 text-xs font-bold shadow-sm transition-colors"
                  >
                    <ArrowLeft className="w-3.5 h-3.5" />
                    <span>Analyze Another Document</span>
                  </button>

                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => setActiveTab('matrix')}
                      className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl border border-slate-200 bg-white hover:bg-slate-50 text-slate-700 text-xs font-semibold shadow-sm transition-colors"
                    >
                      <FileCheck className="w-3.5 h-3.5 text-emerald-600" />
                      <span>Clause Matrix</span>
                    </button>
                    <button
                      onClick={() =>
                        handleAnalyzeText(
                          currentAnalysis.clauses
                            .map((c) => (c.title ? `${c.title}: ${c.original_text}` : c.original_text))
                            .join('\n\n'),
                          currentAnalysis.filename
                        )
                      }
                      disabled={isAnalyzing}
                      className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl border border-slate-200 bg-white hover:bg-slate-50 text-slate-700 text-xs font-semibold shadow-sm transition-colors"
                    >
                      <RefreshCw className={`w-3.5 h-3.5 ${isAnalyzing ? 'animate-spin' : ''}`} />
                      <span>Re-analyze</span>
                    </button>
                  </div>
                </div>

                <RiskOverviewCard analysis={currentAnalysis} onFilterSelect={handleFilterSelect} />

                <div ref={clauseSectionRef} className="grid grid-cols-1 lg:grid-cols-3 gap-6 items-start scroll-mt-20">
                  <div className="lg:col-span-2 space-y-3">
                    <div className="flex items-center justify-between">
                      <h3 className="text-base font-bold text-slate-900 tracking-tight">
                        Evidence-Based Clause Analysis
                      </h3>
                      <span className="text-xs font-semibold text-slate-500">
                        {currentAnalysis.clauses?.length || 0} clauses
                      </span>
                    </div>
                    <ClauseList
                      clauses={currentAnalysis.clauses || []}
                      highCount={currentAnalysis.high_risk_count ?? 0}
                      medCount={currentAnalysis.medium_risk_count ?? 0}
                      lowCount={currentAnalysis.low_risk_count ?? 0}
                      noRiskCount={currentAnalysis.no_risk_count ?? 0}
                      externalFilter={externalFilter}
                    />
                  </div>

                  <div>
                    <RiskChart
                      categoryDistribution={currentAnalysis.category_distribution}
                      totalClauses={currentAnalysis.total_clauses}
                      highCount={currentAnalysis.high_risk_count ?? 0}
                      medCount={currentAnalysis.medium_risk_count ?? 0}
                      lowCount={currentAnalysis.low_risk_count ?? 0}
                      noRiskCount={currentAnalysis.no_risk_count ?? 0}
                    />
                  </div>
                </div>
              </div>
            )}
          </div>
        )}

        {activeTab === 'compare' && <ContractComparison />}
        {activeTab === 'matrix' && <RiskChecklistMatrix clauses={currentAnalysis?.clauses || []} />}
        {activeTab === 'history' && (
          <HistoryList
            history={history}
            onSelectAnalysis={handleSelectAnalysis}
            onRefresh={loadHistory}
          />
        )}
      </main>

      <footer className="border-t border-slate-200 bg-white/70 py-4 text-center text-[11px] text-slate-500">
        LexiRisk provides preliminary automated legal risk analysis for educational &amp; informational purposes only — not legally binding advice.
      </footer>

      <TextInputModal
        isOpen={isPasteModalOpen}
        onClose={() => setIsPasteModalOpen(false)}
        onSubmit={handleAnalyzeText}
        isAnalyzing={isAnalyzing}
      />
      <AuthModal
        isOpen={isAuthModalOpen}
        onClose={() => setIsAuthModalOpen(false)}
        onAuthSuccess={handleAuthSuccess}
      />
    </div>
  );
}
