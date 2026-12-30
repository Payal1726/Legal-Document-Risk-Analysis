# LexiRisk: Intelligent Legal & Employment Document Risk Analysis System

An enterprise-grade, multiplatform document risk analysis platform that extracts, classifies, evaluates, explains in plain English, and provides negotiation recommendations for legal agreements (employment contracts, non-compete covenants, NDAs, contractor agreements, and online Terms of Service / Privacy Policies).

---

## Architecture Overview

LexiRisk is built with a single-source-of-truth architecture:
- **Shared Python FastAPI Backend (`backend/`):** Unified NLP/LLM engine serving both client platforms.
- **React Web Application (`frontend/`):** Full-featured desktop/mobile web portal for document uploads (PDF, DOCX, TXT), risk dashboards, clause breakdown, and PDF export.
- **Chrome Browser Extension (`chrome-extension/`):** Manifest V3 extension to audit Terms of Service and Privacy Policies directly from active webpages with a single click.
- **MongoDB Database:** Persists document metadata, parsed clauses, risk assessments, and historical scans.

```
                              ┌─────────────────────────────────────────┐
                              │           Multiplatform Clients         │
                              └────────────────────┬────────────────────┘
                                                   │
                         ┌─────────────────────────┴─────────────────────────┐
                         ▼                                                   ▼
            ┌─────────────────────────┐                         ┌─────────────────────────┐
            │   React Web Portal      │                         │  Chrome Browser Ext V3  │
            │   (Vite + Tailwind)     │                         │  (Active Webpage / ToS) │
            └────────────┬────────────┘                         └────────────┬────────────┘
                         │                                                   │
                         └─────────────────────────┬─────────────────────────┘
                                                   │ REST API
                                                   ▼
                                 ┌───────────────────────────────────┐
                                 │     Shared FastAPI Backend        │
                                 │       (http://localhost:8000)     │
                                 └─────────────────┬─────────────────┘
                                                   │
                         ┌─────────────────────────┼─────────────────────────┐
                         ▼                         ▼                         ▼
            ┌─────────────────────────┐┌────────────────────────┐┌─────────────────────────┐
            │   Document Extractors   ││   Unified NLP Engine   ││     ReportLab PDF       │
            │  (PyPDF, python-docx,   ││  (Segmenter, Classifier││  (Executive Risk Audit │
            │          TXT)           ││  Scorer, Simplifier,   ││       Generation)       │
            │                         ││     Recommender)       ││                         │
            └─────────────────────────┘└───────────┬────────────┘└─────────────────────────┘
                                                   │
                                                   ▼
                                      ┌─────────────────────────┐
                                      │    MongoDB Database     │
                                      │  (localhost:27017/db)   │
                                      └─────────────────────────┘
```

---

## Core Capabilities

1. **User Authentication & Session Management:**
   - JWT-based authentication with secure salted password hashing (`PBKDF2 SHA-256`).
   - User roles (`Senior Legal Counsel`, `Contract Negotiator`, `Legal Analyst`, `Executive`).
   - 1-Click instant demo login for immediate review.
2. **Multi-Format Document Ingestion:** Upload and parse `.pdf`, `.docx`, and `.txt` agreements, or paste clauses directly.
3. **Clause Redlining & AI Counter-Proposal Generator ("Clause Negotiator"):**
   - Automatically drafts balanced alternative clauses for aggressive contract terms.
   - 1-click copy negotiated counter-proposals to clipboard for instant use in negotiations.
4. **Contract Comparison & Risk Delta Matrix ("Draft A vs. Draft B"):**
   - Compare two contract versions (e.g. Initial Offer vs. Counter-Offer).
   - Computes real-time Risk Score Delta and high-risk clause reduction.
5. **Legal Clause Checklist Matrix:**
   - Audits whether standard vital clauses (Termination, Severance, Non-Compete, NDA, IP, Indemnity, etc.) are Balanced, High Risk, or Missing entirely.
6. **Clause Segmentation & Classification:** Intelligently splits contracts into legal clauses and classifies them across 11 key categories.
7. **Objective Risk Detection & Scoring:** Evaluates clauses against legal red flags and computes weighted risk scores (`High`, `Medium`, `Low`).
8. **Plain-English Explanations:** Converts complex legalese into clear, layman-friendly explanations.
9. **Executive PDF Reports & Multi-Format Exports:**
   - Downloadable formatted PDF audit reports via ReportLab.
   - Markdown summary export.
   - Copyable executive assessment summary.
10. **Direct Webpage Scanning (Chrome Extension Manifest V3):** Extracts and audits Terms of Service or Privacy Policies directly from active tabs or highlighted text.

---

## Directory Structure

```text
Legal-Document-Risk-Analysis/
├── backend/                               # Shared Python FastAPI Service
│   ├── requirements.txt
│   ├── .env.example
│   ├── app/
│   │   ├── main.py                        # FastAPI entrypoint & CORS configuration
│   │   ├── config.py                      # Application settings & environment variables
│   │   ├── database.py                    # MongoDB connection & collections
│   │   ├── models/                        # Pydantic schemas (Document, Clause, Analysis)
│   │   ├── routers/                       # Shared API endpoints
│   │   │   ├── document_router.py         # Upload PDF, DOCX, TXT
│   │   │   ├── analysis_router.py         # Document analysis & history
│   │   │   ├── web_analysis_router.py     # Webpage scan endpoint for Chrome Extension
│   │   │   └── report_router.py           # Downloadable PDF report generation
│   │   └── services/                      # Document parser, NLP engine, & PDF builder
│   │       ├── document_parser.py
│   │       ├── report_generator.py
│   │       └── nlp_engine/
│   │           ├── clause_segmenter.py
│   │           ├── clause_classifier.py
│   │           ├── risk_detector.py
│   │           ├── simplifier.py
│   │           ├── recommender.py
│   │           └── llm_enhancer.py
│   └── tests/                             # Automated test suite (13 passing tests)
│
├── frontend/                              # React Web Application (Vite + Tailwind)
│   ├── package.json
│   ├── src/
│   │   ├── App.jsx                        # Main state & view controller
│   │   ├── components/
│   │   │   ├── Navbar.jsx                 # Top bar with API status
│   │   │   ├── FileUpload.jsx             # Drag-and-drop & sample contract loader
│   │   │   ├── TextInputModal.jsx         # Direct text input modal
│   │   │   ├── RiskOverviewCard.jsx       # Score gauge & high/med/low counters
│   │   │   ├── RiskChart.jsx              # Category breakdown chart
│   │   │   ├── ClauseList.jsx             # Filterable by risk level & category
│   │   │   ├── ClauseCard.jsx             # Clause details, Plain English & advice
│   │   │   └── HistoryList.jsx            # Past analyses loaded from MongoDB
│   │   └── services/api.js                # Unified Axios client
│
├── chrome-extension/                      # Manifest V3 Chrome Extension
│   ├── manifest.json
│   ├── popup/                             # Modern popup UI (HTML/CSS/JS)
│   ├── content/content.js                 # Webpage ToS & selection extractor
│   ├── background/background.js           # Extension service worker & risk badge
│   └── icons/                             # Extension icons (16, 48, 128 px)
│
├── start_backend.bat                      # One-click backend startup script
├── start_frontend.bat                     # One-click frontend startup script
└── README.md
```

---

## Quick Start Guide

### 1. Prerequisites
- **Python 3.10+** (Python 3.12 verified)
- **Node.js 18+** & npm (Node v20.18.0 verified)
- **MongoDB** running locally on port 27017 (e.g., standard Windows Service or `mongod`)

---

### 2. Backend Setup & Startup

The backend virtual environment and dependencies are already configured in `backend/venv`.

To start the backend server:
```powershell
.\start_backend.bat
```
Or manually via terminal:
```powershell
cd backend
$env:PYTHONPATH = (Get-Location).Path
.\venv\Scripts\uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
- API will be accessible at: `http://localhost:8000`
- Interactive Swagger Documentation: `http://localhost:8000/docs`

To run the automated test suite:
```powershell
$env:PYTHONPATH = "backend"
backend\venv\Scripts\pytest backend\tests -v
```

---

### 3. React Web Application Startup

```powershell
.\start_frontend.bat
```
Or manually via terminal:
```powershell
cd frontend
npm run dev
```
- Web Application will be live at: `http://localhost:5173`

---

### 4. Chrome Extension Installation (Manifest V3)

1. Open Google Chrome and navigate to `chrome://extensions/`.
2. Toggle **Developer mode** on (top-right corner).
3. Click the **Load unpacked** button (top-left).
4. Select the `chrome-extension` directory inside this project:
   `c:\Users\payal\OneDrive\Documents\Legal-Document-Risk-Analysis\chrome-extension`
5. The **LexiRisk - Legal & Terms of Service Scanner** icon will appear in your Chrome toolbar.
6. Click the extension icon on any webpage (or open Terms of Service / Privacy Policy) to scan terms or highlighted text in real time.

---

## REST API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Health check & MongoDB connection status |
| `POST` | `/api/documents/upload` | Multipart file upload (`.pdf`, `.docx`, `.txt`) |
| `POST` | `/api/documents/raw` | Raw text submission |
| `POST` | `/api/analysis` | Run comprehensive NLP risk analysis on document text |
| `GET` | `/api/analysis/{id}` | Retrieve stored analysis report by ID |
| `GET` | `/api/analysis/history/list` | Retrieve recent document audit records from MongoDB |
| `POST` | `/api/web/analyze` | Dedicated endpoint for Chrome Extension (URL / ToS / selected text) |
| `GET` | `/api/reports/{id}/pdf` | Generate and download professional executive PDF audit report |

---

## License & Legal Disclaimer
This system uses automated Natural Language Processing algorithms for educational and risk awareness purposes. It does not replace formal legal counsel from a certified attorney.

