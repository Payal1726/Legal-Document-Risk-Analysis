// Background service worker for LexiRisk Chrome Extension

chrome.runtime.onInstalled.addListener(() => {
  console.log('LexiRisk Legal Scanner Extension installed.');
});

// Listen for risk badge updates from popup
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message.action === 'UPDATE_BADGE') {
    const { riskLevel, score, tabId } = message;

    let text = '';
    let color = '#64748B';

    if (riskLevel === 'High') {
      text = '!';
      color = '#DC2626';
    } else if (riskLevel === 'Medium') {
      text = '▲';
      color = '#D97706';
    } else if (riskLevel === 'Low') {
      text = '✓';
      color = '#16A34A';
    }

    if (tabId) {
      chrome.action.setBadgeText({ text, tabId });
      chrome.action.setBadgeBackgroundColor({ color, tabId });
    } else {
      chrome.action.setBadgeText({ text });
      chrome.action.setBadgeBackgroundColor({ color });
    }

    sendResponse({ success: true });
  }
  return true;
});

