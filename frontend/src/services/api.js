import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const client = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Attach Authorization header if token exists
client.interceptors.request.use((config) => {
  const token = localStorage.getItem('lexirisk_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const apiService = {
  // Health
  checkHealth: async () => {
    const response = await client.get('/api/health');
    return response.data;
  },

  // Authentication
  login: async (email, password) => {
    const response = await client.post('/api/auth/login', { email, password });
    if (response.data.access_token) {
      localStorage.setItem('lexirisk_token', response.data.access_token);
      localStorage.setItem('lexirisk_user', JSON.stringify(response.data.user));
    }
    return response.data;
  },

  register: async (userData) => {
    const response = await client.post('/api/auth/register', userData);
    if (response.data.access_token) {
      localStorage.setItem('lexirisk_token', response.data.access_token);
      localStorage.setItem('lexirisk_user', JSON.stringify(response.data.user));
    }
    return response.data;
  },

  demoLogin: async () => {
    const response = await client.post('/api/auth/demo');
    if (response.data.access_token) {
      localStorage.setItem('lexirisk_token', response.data.access_token);
      localStorage.setItem('lexirisk_user', JSON.stringify(response.data.user));
    }
    return response.data;
  },

  getMe: async () => {
    const response = await client.get('/api/auth/me');
    return response.data;
  },

  logout: () => {
    localStorage.removeItem('lexirisk_token');
    localStorage.removeItem('lexirisk_user');
  },

  getCurrentUser: () => {
    const stored = localStorage.getItem('lexirisk_user');
    return stored ? JSON.parse(stored) : null;
  },

  // Document Uploads
  uploadFile: async (file) => {
    const formData = new FormData();
    formData.append('file', file);
    const response = await client.post('/api/documents/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  uploadRawText: async (title, text) => {
    const response = await client.post('/api/documents/raw', {
      title,
      text,
    });
    return response.data;
  },

  // Document Analysis
  runAnalysis: async (documentId, text, filename) => {
    const response = await client.post('/api/analysis', {
      document_id: documentId,
      text,
      filename,
    });
    return response.data;
  },

  getAnalysis: async (analysisId) => {
    const response = await client.get(`/api/analysis/${analysisId}`);
    return response.data;
  },

  // History
  getHistory: async (limit = 20) => {
    const response = await client.get(`/api/analysis/history/list?limit=${limit}`);
    return response.data;
  },

  // Web Scan (ToS / Privacy Policy)
  scanWebPolicy: async (url, title, pageText, selectedText) => {
    const response = await client.post('/api/web/analyze', {
      url,
      title,
      page_text: pageText,
      selected_text: selectedText,
    });
    return response.data;
  },

  // PDF Report Download URL
  getPdfReportUrl: (analysisId) => {
    return `${API_BASE_URL}/api/reports/${analysisId}/pdf`;
  },
};

export default apiService;
