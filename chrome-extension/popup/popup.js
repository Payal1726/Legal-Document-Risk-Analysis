const BACKEND_BASE = 'http://localhost:8000';
const WEBAPP_BASE = 'http://localhost:5173';

const SAMPLE_TOS = `TERMS OF SERVICE AND USER AGREEMENT

1. UNILATERAL MODIFICATIONS
We reserve the right to modify, amend, or replace these terms and privacy policies at any time in our sole discretion without prior notice to you. Your continued use of the service constitutes binding acceptance of all changes.

2. CLASS ACTION WAIVER AND JURY TRIAL
You agree that any dispute resolution proceedings will be conducted solely on an individual basis and not in a class, consolidated, or representative action. You expressly waive any constitutional right to a jury trial in any court of competent jurisdiction.

3. DISCLAIMER OF ALL WARRANTIES AND LIMITATION OF LIABILITY
The service is provided strictly "AS IS". Under no circumstances shall the company be liable for any direct, indirect, incidental, or consequential damages whatsoever, even if advised of the possibility of such damages.

4. USER DATA COLLECTION AND TRACKING
We collect your location, device identifier, and browsing activity, and may share your personal data with third-party marketing and advertising partners.`;

let currentAnalysis = null;
let activeTabInfo = null;

document.addEventListener('DOMContentLoaded', async () => {
  initUI();
  await checkBackendStatus();
  await loadActiveTabInfo();
});

function initUI() {
  document.getElementById('btn-scan-page').addEventListener('click', () => triggerScan(false));
  document.getElementById('btn-scan-selected').addEventListener('click', () => triggerScan(true));
  document.getElementById('btn-test-sample').addEventListener('click', runSampleScan);
  document.getElementById('btn-rescan').addEventListener('click', showScanView);
  document.getElementById('btn-open-webapp').addEventListener('click', openWebApp);
  document.getElementById('btn-download-pdf').addEventListener('click', downloadPdf);
}

async function checkBackendStatus() {
  const statusEl = document.getElementById('backend-status');
  try {
    const res = await fetch(`${BACKEND_BASE}/api/health`, { method: 'GET' });
    if (res.ok) {
      statusEl.className = 'status-indicator online';
      statusEl.querySelector('.status-text').textContent = 'API Connected';
      hideError();
    } else {
      throw new Error();
    }
  } catch {
    statusEl.className = 'status-indicator offline';
    statusEl.querySelector('.status-text').textContent = 'API Offline';
    showError('Backend API (localhost:8000) is unreachable. Please start the backend service.');
  }
}

async function loadActiveTabInfo() {
  try {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    if (tab) {
      activeTabInfo = tab;
      document.getElementById('active-page-title').textContent = tab.title || 'Active Tab';
      document.getElementById('active-page-url').textContent = tab.url || '--';
    }
  } catch (err) {
    console.error('Failed to get active tab:', err);
  }
}

async function triggerScan(onlySelected = false) {
  if (!activeTabInfo || !activeTabInfo.id) {
    showError('Could not identify active browser tab.');
    return;
  }

  showLoadingView();
  hideError();

  try {
    // Inject and execute extract from content script
    chrome.tabs.sendMessage(activeTabInfo.id, { action: 'EXTRACT_TERMS' }, async (response) => {
      if (chrome.runtime.lastError || !response) {
        // Content script might need injection if tab was open before extension installed
        try {
          await chrome.scripting.executeScript({
            target: { tabId: activeTabInfo.id },
            files: ['content/content.js']
          });
          // Retry message
          chrome.tabs.sendMessage(activeTabInfo.id, { action: 'EXTRACT_TERMS' }, (retryRes) => {
            if (retryRes) {
              processExtractionAndAnalyze(retryRes, onlySelected);
            } else {
              fallbackToSampleOrError();
            }
          });
        } catch {
          fallbackToSampleOrError();
        }
        return;
      }

      processExtractionAndAnalyze(response, onlySelected);
    });
  } catch (err) {
    showError('Failed to extract webpage terms: ' + err.message);
    showScanView();
  }
}

function fallbackToSampleOrError() {
  showError('Could not extract text from this page. You can try the sample ToS button below.');
  showScanView();
}

async function processExtractionAndAnalyze(extractedData, onlySelected) {
  const textToAnalyze = onlySelected ? extractedData.selectedText : (extractedData.pageText || extractedData.selectedText);

  if (!textToAnalyze || textToAnalyze.trim().length < 20) {
    showError(
      onlySelected
        ? 'No text is currently highlighted. Select legal text on the page or use "Scan Terms on this Page".'
        : 'The page text is too short or empty. Try selecting text manually.'
    );
    showScanView();
    return;
  }

  await callAnalyzeAPI({
    url: extractedData.url,
    title: extractedData.title,
    page_text: textToAnalyze,
    selected_text: onlySelected ? extractedData.selectedText : null
  });
}

async function runSampleScan() {
  showLoadingView();
  hideError();

  await callAnalyzeAPI({
    url: 'https://example.com/terms-of-service',
    title: 'Sample SaaS Terms of Service',
    page_text: SAMPLE_TOS,
    selected_text: null
  });
}

async function callAnalyzeAPI(payload) {
  try {
    const response = await fetch(`${BACKEND_BASE}/api/web/analyze`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });

    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.detail || 'Analysis request failed.');
    }

    const data = await response.json();
    currentAnalysis = data;
    renderResults(data);

    // Update extension badge
    chrome.runtime.sendMessage({
      action: 'UPDATE_BADGE',
      riskLevel: data.overall_risk_level,
      score: data.overall_risk_score,
      tabId: activeTabInfo?.id
    });
  } catch (err) {
    showError(err.message || 'Error communicating with NLP backend.');
    showScanView();
  }
}

function renderResults(data) {
  document.getElementById('overall-score-num').textContent = Math.round(data.overall_risk_score || 0);
  const trustEl = document.getElementById('overall-trust-num');
  if (trustEl) trustEl.textContent = Math.round(data.trust_score || 0);

  const badgeEl = document.getElementById('overall-risk-badge');
  badgeEl.textContent = `${(data.overall_risk_level || 'Low').toUpperCase()} RISK`;
  badgeEl.className = 'badge ' + (
    data.overall_risk_level === 'High' ? 'badge-high' :
    data.overall_risk_level === 'Medium' ? 'badge-med' :
    data.overall_risk_level === 'No Risk' ? 'badge-norisk' : 'badge-low'
  );

  document.getElementById('count-high').textContent = data.high_risk_count || 0;
  document.getElementById('count-med').textContent = data.medium_risk_count || 0;
  document.getElementById('count-low').textContent = data.low_risk_count || 0;
  const noRiskEl = document.getElementById('count-norisk');
  if (noRiskEl) noRiskEl.textContent = data.no_risk_count || 0;

  document.getElementById('executive-summary-text').textContent = data.executive_summary || '';

  // Critical Flags
  const flagsContainer = document.getElementById('critical-flags-container');
  const flagsList = document.getElementById('flags-list');
  flagsList.innerHTML = '';

  if (data.top_critical_flags && data.top_critical_flags.length > 0) {
    flagsContainer.classList.remove('hidden');
    data.top_critical_flags.slice(0, 4).forEach(flag => {
      const pill = document.createElement('span');
      pill.className = 'flag-pill';
      pill.textContent = `⚠ ${flag}`;
      flagsList.appendChild(pill);
    });
  } else {
    flagsContainer.classList.add('hidden');
  }

  // Render Clauses with Evidence & Flag Type
  const clausesContainer = document.getElementById('clauses-container');
  clausesContainer.innerHTML = '';
  document.getElementById('clauses-total-label').textContent = `${data.total_clauses} Clauses`;

  data.clauses.forEach((clause, index) => {
    const item = document.createElement('div');
    item.className = 'clause-item';

    const riskBadgeClass =
      clause.risk_level === 'High' ? 'badge-high' :
      clause.risk_level === 'Medium' ? 'badge-med' :
      clause.risk_level === 'No Risk' ? 'badge-norisk' : 'badge-low';

    const isGreen = clause.flag_type === 'green' || clause.risk_level === 'No Risk' || clause.risk_level === 'Low';
    const header = document.createElement('div');
    header.className = 'clause-item-header';
    const titleSpan = document.createElement('span');
    titleSpan.className = 'clause-item-title';
    titleSpan.textContent = clause.title;
    const badgeSpan = document.createElement('span');
    badgeSpan.className = `badge ${riskBadgeClass}`;
    badgeSpan.textContent = clause.risk_level;
    header.appendChild(titleSpan);
    header.appendChild(badgeSpan);

    const body = document.createElement('div');
    body.className = 'clause-item-body hidden';
    body.id = `clause-body-${index}`;

    if (clause.evidence_excerpt) {
      const quote = document.createElement('div');
      quote.className = `evidence-quote ${isGreen ? 'green' : ''}`;
      quote.textContent = `"${clause.evidence_excerpt}"`;
      body.appendChild(quote);
    }

    const plainBox = document.createElement('div');
    plainBox.className = 'clause-plain-box';
    const strong = document.createElement('strong');
    strong.textContent = 'Plain English: ';
    plainBox.appendChild(strong);
    plainBox.appendChild(document.createTextNode(clause.plain_english || ''));
    body.appendChild(plainBox);

    if (clause.risk_reasons && clause.risk_reasons.length > 0) {
      const reasonDiv = document.createElement('div');
      reasonDiv.style.cssText = `color: ${isGreen ? '#15803d' : '#b91c1c'}; font-size: 10px; margin-bottom: 4px;`;
      reasonDiv.textContent = `• ${clause.risk_reasons[0]}`;
      body.appendChild(reasonDiv);
    }

    if (clause.recommendations && clause.recommendations.length > 0) {
      const recDiv = document.createElement('div');
      recDiv.className = 'clause-advice';
      recDiv.textContent = `✓ ${clause.recommendations[0]}`;
      body.appendChild(recDiv);
    }

    header.addEventListener('click', () => {
      body.classList.toggle('hidden');
    });

    item.appendChild(header);
    item.appendChild(body);
    clausesContainer.appendChild(item);
  });

  showResultsView();
}

function showScanView() {
  document.getElementById('scan-view').classList.remove('hidden');
  document.getElementById('loading-view').classList.add('hidden');
  document.getElementById('results-view').classList.add('hidden');
}

function showLoadingView() {
  document.getElementById('scan-view').classList.add('hidden');
  document.getElementById('loading-view').classList.remove('hidden');
  document.getElementById('results-view').classList.add('hidden');
}

function showResultsView() {
  document.getElementById('scan-view').classList.add('hidden');
  document.getElementById('loading-view').classList.add('hidden');
  document.getElementById('results-view').classList.remove('hidden');
}

function showError(msg) {
  const banner = document.getElementById('error-banner');
  document.getElementById('error-message').textContent = msg;
  banner.classList.remove('hidden');
}

function hideError() {
  document.getElementById('error-banner').classList.add('hidden');
}

function openWebApp() {
  chrome.tabs.create({ url: WEBAPP_BASE });
}

function downloadPdf() {
  if (currentAnalysis && currentAnalysis.id) {
    const url = `${BACKEND_BASE}/api/reports/${currentAnalysis.id}/pdf`;
    chrome.tabs.create({ url });
  }
}

