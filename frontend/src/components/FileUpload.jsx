import React, { useState, useRef } from 'react';
import {
  Upload,
  FileText,
  ArrowRight,
  AlertCircle,
  FileCode,
  ShieldCheck,
  SearchCheck,
  Scale,
  Gauge,
  Globe,
  CheckCircle2,
  Briefcase,
} from 'lucide-react';

const SAMPLE_EMPLOYMENT = `This Employment Agreement is entered into between ABC Technologies Pvt. Ltd. and the Employee.
1. Employment Period: The employee agrees to work with the company for a minimum period of three years from the date of joining.
2. Employment Bond: If the employee resigns before completing three years, the employee shall pay the company a penalty of INR 5,00,000, irrespective of reason.
3. Salary Deduction: The company reserves the right to deduct any amount from the employee's salary without prior notification if the management believes loss occurred.
4. Termination: The company reserves the unrestricted right to terminate the employee at any time without providing prior notice, explanation, or severance.
5. Non-Compete: After leaving the company, the employee shall not work for, establish, or provide services to any competing organization anywhere for two years.
6. Intellectual Property: All inventions, software, ideas, research, and creative work developed by the employee during employment or outside working hours belong to the company.
7. Confidentiality: The employee shall not disclose any information related to the company indefinitely, including information that has become public knowledge.
8. Liability: The employee shall be personally responsible for all direct, indirect, incidental, and consequential losses suffered by the company.
9. Policy Modification: The company may modify any employment condition, salary structure, benefits, or responsibilities at any time without prior notice.
10. Final Settlement: The company may withhold the employee's final salary and other payments until management determines that all obligations are cleared.
11. Monthly Salary: Base salary is payable monthly on the last business day via direct bank deposit.`;

const SAMPLE_TOS = `Welcome to XYZ Online Services. By accessing our website, you agree to the following terms.
1. Users agree that all payments made through the website are strictly non-refundable under all circumstances.
2. The company reserves the right to modify these terms and conditions at any time without notifying users.
3. The company shall not be responsible for any financial loss, data loss, service interruption, or damages arising from the use of its platform.
4. Users grant the company permanent, worldwide, irrevocable, royalty-free rights to use, modify, distribute, and sell all content uploaded by users.
5. The company may suspend or terminate user accounts without providing any reason or prior notification.
6. Users agree to indemnify the company against all claims, damages, legal expenses, and financial losses, regardless of whether such losses were caused by the user.
7. The company may automatically renew subscriptions without obtaining additional confirmation from users.
8. Users authorize the company to share their personal information with any third party for commercial purposes without further consent.
9. The company may retain personal information indefinitely, even after account deletion.
10. Any dispute shall be resolved exclusively through arbitration at a location selected by the company.`;

const PIPELINE_STEPS = [
  'File validation',
  'Text extraction / OCR',
  'Clause segmentation',
  'NLP risk analysis',
  'Risk & Trust scoring',
];

export default function FileUpload({
  onUploadFile,
  onAnalyzeText,
  isAnalyzing,
  onOpenPasteModal,
  ocrAvailable,
}) {
  const [dragActive, setDragActive] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const [errorMessage, setErrorMessage] = useState('');
  const fileInputRef = useRef(null);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const validateAndSetFile = (file) => {
    setErrorMessage('');
    if (!file) return;

    const allowed = ['pdf', 'docx', 'doc', 'txt', 'text', 'md'];
    const ext = file.name.split('.').pop().toLowerCase();

    if (!allowed.includes(ext)) {
      setErrorMessage(`Unsupported format: .${ext}. Please upload a PDF, DOCX, or TXT file.`);
      return;
    }
    if (file.size === 0) {
      setErrorMessage('Selected file is empty (0 bytes).');
      return;
    }
    if (file.size > 20 * 1024 * 1024) {
      setErrorMessage('File size exceeds the 20 MB limit.');
      return;
    }
    setSelectedFile(file);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      validateAndSetFile(e.dataTransfer.files[0]);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (selectedFile) onUploadFile(selectedFile);
  };

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Hero Banner */}
      <section className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-[#0B1220] via-[#111C33] to-[#172544] text-white p-8 md:p-10 shadow-xl">
        <div className="absolute -top-24 -right-24 w-72 h-72 rounded-full bg-sky-500/15 blur-3xl pointer-events-none" />
        <div className="absolute -bottom-24 -left-24 w-72 h-72 rounded-full bg-indigo-500/15 blur-3xl pointer-events-none" />

        <div className="relative grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
          <div className="lg:col-span-7 space-y-4">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/10 border border-white/15 text-[11px] font-semibold text-sky-200">
              <ShieldCheck className="w-3.5 h-3.5 text-emerald-400" />
              <span>Evidence-Based Legal & Employment Risk Analysis</span>
            </div>

            <h1 className="text-3xl md:text-4xl font-extrabold tracking-tight leading-tight">
              Spot unfair clauses <span className="text-sky-400">before you sign.</span>
            </h1>

            <p className="text-sm md:text-[15px] text-slate-300 max-w-2xl leading-relaxed">
              Upload any employment agreement, NDA, or Terms of Service. LexiRisk extracts every clause,
              classifies severity across <strong className="text-white">No Risk, Low, Medium, and High</strong> tiers,
              computes transparent <strong className="text-white">Risk &amp; Trust Scores</strong>, and highlights
              exact verbatim evidence with plain-English explanations.
            </p>

            {/* Pipeline Mini-Stepper */}
            <div className="flex flex-wrap items-center gap-2 pt-2">
              {PIPELINE_STEPS.map((step, i) => (
                <div key={step} className="flex items-center gap-1.5 text-[11px] font-medium text-slate-300">
                  <span className="w-5 h-5 rounded-full bg-white/10 border border-white/15 text-[10px] font-bold text-sky-300 flex items-center justify-center">
                    {i + 1}
                  </span>
                  <span>{step}</span>
                  {i < PIPELINE_STEPS.length - 1 && <span className="text-slate-600 ml-0.5">→</span>}
                </div>
              ))}
            </div>
          </div>

          {/* Right Upload Card inside Hero */}
          <div className="lg:col-span-5">
            <form
              onSubmit={handleSubmit}
              onDragEnter={handleDrag}
              className="bg-white text-slate-900 rounded-2xl p-5 shadow-2xl border border-slate-200/80"
            >
              {errorMessage && (
                <div className="mb-3 p-3 bg-rose-50 border border-rose-200 rounded-xl text-rose-800 text-xs flex items-start gap-2">
                  <AlertCircle className="w-4 h-4 shrink-0 text-rose-600 mt-0.5" />
                  <span>{errorMessage}</span>
                </div>
              )}

              <div
                onDragEnter={handleDrag}
                onDragLeave={handleDrag}
                onDragOver={handleDrag}
                onDrop={handleDrop}
                onClick={() => fileInputRef.current?.click()}
                className={`border-2 border-dashed rounded-xl p-6 text-center cursor-pointer transition-all ${
                  dragActive
                    ? 'border-sky-500 bg-sky-50 scale-[1.01]'
                    : selectedFile
                    ? 'border-emerald-400 bg-emerald-50/40'
                    : 'border-slate-300 hover:border-sky-500 hover:bg-slate-50'
                }`}
              >
                <input
                  ref={fileInputRef}
                  type="file"
                  accept=".pdf,.docx,.doc,.txt,.md"
                  onChange={(e) => e.target.files?.[0] && validateAndSetFile(e.target.files[0])}
                  className="hidden"
                />

                <div className={`w-12 h-12 mx-auto rounded-xl flex items-center justify-center mb-3 ${
                  selectedFile ? 'bg-emerald-100 text-emerald-700' : 'bg-slate-900 text-white'
                }`}>
                  {selectedFile ? <CheckCircle2 className="w-6 h-6" /> : <Upload className="w-6 h-6" />}
                </div>

                {selectedFile ? (
                  <div className="space-y-1">
                    <div className="inline-flex items-center gap-1.5 px-2.5 py-1 bg-white border border-emerald-200 rounded-lg text-slate-900 text-xs font-semibold max-w-full">
                      <FileText className="w-3.5 h-3.5 text-emerald-600 shrink-0" />
                      <span className="truncate max-w-[210px]">{selectedFile.name}</span>
                    </div>
                    <p className="text-[11px] text-slate-500">
                      {(selectedFile.size / 1024).toFixed(1)} KB · Click to change file
                    </p>
                  </div>
                ) : (
                  <div>
                    <p className="text-sm font-bold text-slate-900">
                      Drop your document here, or <span className="text-sky-600 underline">browse</span>
                    </p>
                    <p className="text-[11px] text-slate-500 mt-1">
                      PDF, DOCX, or TXT · Max 20 MB{ocrAvailable ? ' · OCR enabled' : ''}
                    </p>
                  </div>
                )}
              </div>

              <button
                type="submit"
                disabled={!selectedFile || isAnalyzing}
                className="mt-3 w-full inline-flex items-center justify-center gap-2 px-5 py-2.5 rounded-xl bg-slate-900 hover:bg-slate-800 text-white font-bold text-xs transition-all disabled:opacity-40 disabled:cursor-not-allowed shadow-sm"
              >
                {isAnalyzing ? (
                  <>
                    <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                    <span>Running NLP Pipeline...</span>
                  </>
                ) : (
                  <>
                    <span>Analyze Uploaded Document</span>
                    <ArrowRight className="w-4 h-4" />
                  </>
                )}
              </button>

              <div className="mt-3 flex items-center gap-2">
                <button
                  type="button"
                  onClick={onOpenPasteModal}
                  disabled={isAnalyzing}
                  className="flex-1 inline-flex items-center justify-center gap-1.5 px-3 py-2 rounded-xl border border-slate-200 hover:bg-slate-50 text-slate-700 font-semibold text-xs transition-colors"
                >
                  <FileCode className="w-3.5 h-3.5 text-slate-500" />
                  <span>Paste Text</span>
                </button>
              </div>
            </form>
          </div>
        </div>
      </section>

      {/* Instant Sample Demos */}
      <section className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <button
          type="button"
          onClick={() => onAnalyzeText(SAMPLE_EMPLOYMENT, 'Sample_Employment_Agreement.txt')}
          disabled={isAnalyzing}
          className="text-left group bg-white hover:border-sky-400 rounded-2xl border border-slate-200 p-5 shadow-sm transition-all flex items-start gap-4"
        >
          <div className="w-11 h-11 rounded-xl bg-rose-50 border border-rose-100 text-rose-600 flex items-center justify-center shrink-0">
            <Briefcase className="w-5 h-5" />
          </div>
          <div className="flex-1 min-w-0">
            <div className="flex items-center justify-between gap-2">
              <h3 className="text-sm font-bold text-slate-900 group-hover:text-sky-700 transition-colors">
                Try Sample Employment Agreement
              </h3>
              <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-rose-100 text-rose-700 shrink-0">
                11 Clauses
              </span>
            </div>
            <p className="text-xs text-slate-500 mt-1">
              Tests INR 5,00,000 employment bond, salary deduction, termination without notice, 2-year non-compete, off-hours IP, and final settlement withholding.
            </p>
          </div>
        </button>

        <button
          type="button"
          onClick={() => onAnalyzeText(SAMPLE_TOS, 'Sample_Website_Terms.txt')}
          disabled={isAnalyzing}
          className="text-left group bg-white hover:border-sky-400 rounded-2xl border border-slate-200 p-5 shadow-sm transition-all flex items-start gap-4"
        >
          <div className="w-11 h-11 rounded-xl bg-amber-50 border border-amber-100 text-amber-600 flex items-center justify-center shrink-0">
            <Globe className="w-5 h-5" />
          </div>
          <div className="flex-1 min-w-0">
            <div className="flex items-center justify-between gap-2">
              <h3 className="text-sm font-bold text-slate-900 group-hover:text-sky-700 transition-colors">
                Try Sample Website Terms &amp; Conditions
              </h3>
              <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-amber-100 text-amber-700 shrink-0">
                10 Clauses
              </span>
            </div>
            <p className="text-xs text-slate-500 mt-1">
              Tests non-refundable payments, silent terms changes, perpetual content license, auto-renewal, indefinite data retention, and forced arbitration.
            </p>
          </div>
        </button>
      </section>

      {/* Capabilities Grid */}
      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          {
            icon: Gauge,
            title: '4-Tier Risk Formula',
            desc: 'Weighted score using No Risk (0), Low (0.33), Medium (0.67), and High (1.00) clauses.',
          },
          {
            icon: ShieldCheck,
            title: 'Transparent Trust Score',
            desc: 'Separate confidence score derived from extraction, segmentation, classification, and evidence.',
          },
          {
            icon: SearchCheck,
            title: 'Evidence-Based Flags',
            desc: 'Separates Red Flags & Green Flags with verbatim quotes and page/clause locations.',
          },
          {
            icon: Scale,
            title: 'Counter-Proposal Redlines',
            desc: 'Actionable plain-English guidance plus balanced substitute wording you can copy in 1 click.',
          },
        ].map((cap) => {
          const Icon = cap.icon;
          return (
            <div key={cap.title} className="bg-white rounded-2xl border border-slate-200/80 p-4 shadow-sm">
              <div className="w-8 h-8 rounded-lg bg-slate-100 text-slate-700 flex items-center justify-center mb-2.5">
                <Icon className="w-4 h-4" />
              </div>
              <h4 className="text-xs font-bold text-slate-900">{cap.title}</h4>
              <p className="text-[11px] text-slate-500 mt-1 leading-relaxed">{cap.desc}</p>
            </div>
          );
        })}
      </section>

      {/* Preliminary Notice */}
      <p className="text-center text-[11px] text-slate-500">
        Disclaimer: LexiRisk provides preliminary automated risk analysis for informational purposes only — it is not legally binding advice.
      </p>
    </div>
  );
}
