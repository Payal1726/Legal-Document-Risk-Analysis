// Content script for extracting legal text and terms from the current webpage

chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.action === 'EXTRACT_TERMS') {
    const selected = window.getSelection().toString().trim();
    const pageText = extractCleanLegalText();

    sendResponse({
      success: true,
      url: window.location.href,
      title: document.title,
      selectedText: selected || null,
      pageText: pageText
    });
  }
  return true; // Keep message channel open for async response
});

function extractCleanLegalText() {
  // Check common legal content container selectors first
  const legalSelectors = [
    'article',
    'main',
    '.terms-of-service',
    '.privacy-policy',
    '.terms-container',
    '.legal-content',
    '#terms',
    '#privacy',
    '.tos',
    '.entry-content',
    '.post-content'
  ];

  for (const selector of legalSelectors) {
    const el = document.querySelector(selector);
    if (el && el.innerText && el.innerText.trim().length > 300) {
      return cleanText(el.innerText);
    }
  }

  // Fallback: Clone body, remove non-content elements, and get innerText
  const clone = document.body.cloneNode(true);
  const elementsToRemove = clone.querySelectorAll(
    'script, style, nav, footer, header, noscript, svg, button, form, iframe, [aria-hidden="true"]'
  );
  elementsToRemove.forEach(el => el.remove());

  return cleanText(clone.innerText || document.body.innerText || '');
}

function cleanText(raw) {
  if (!raw) return '';
  // Collapse whitespace and multiple newlines
  return raw
    .replace(/\r\n/g, '\n')
    .replace(/\r/g, '\n')
    .replace(/\n{3,}/g, '\n\n')
    .replace(/[ \t]+/g, ' ')
    .trim();
}

