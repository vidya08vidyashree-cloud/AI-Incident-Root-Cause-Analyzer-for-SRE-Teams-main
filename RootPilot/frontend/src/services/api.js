import axios from 'axios';

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000/api';

const api = axios.create({
  baseURL: API_BASE,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  }
});

// Metrics API
export const metricsAPI = {
  getCurrent: (params = {}) => api.get('/metrics/current', { params }),
  getHistory: (limit = 100) => api.get(`/metrics/history?limit=${limit}`),
  getServiceMetrics: () => api.get('/metrics/services'),
  getTrends: () => api.get('/metrics/trends'),
};

// Incidents API
export const incidentsAPI = {
  getAll: () => api.get('/incidents'),
  getActive: () => api.get('/incidents/active'),
  getActiveGrouped: () => api.get('/incidents/active-grouped'),
  getIncident: (id) => api.get(`/incidents/${id}`),
  resolve: (id) => api.post(`/incidents/${id}/resolve`),
  simulate: (type) => api.post('/incidents/simulate', { type }),
  getSummary: () => api.get('/incidents/summary'),
  getTimeline: (id) => api.get(`/incidents/timeline/${id}`),
  getStats: () => api.get('/incidents/stats'),
};

// AI API
export const aiAPI = {
  analyze: (incidentId) => api.get(`/ai/analyze/${incidentId}`),
  chat: (messages) => api.post('/ai/chat', { messages }),
  debug: (event) => api.post('/ai/debug', { event }),
  getSummary: () => api.get('/ai/summary'),
  getRecommendations: (incidentId) => api.get('/ai/recommendations', { params: incidentId ? { incident_id: incidentId } : {} }),
  predict: () => api.get('/ai/predict'),
  explain: (incidentId) => api.get(`/ai/explain/${incidentId}`),
};

// Logs API
export const logsAPI = {
  getLive: (limit = 50) => api.get(`/logs/live?limit=${limit}`),
  getSummary: () => api.get('/logs/summary'),
  getErrors: (limit = 30) => api.get(`/logs/errors?limit=${limit}`),
  getTrends: () => api.get('/logs/trends'),
};

// Project upload API
export const projectAPI = {
  upload: (fileOrFormData) => {
    const formData = fileOrFormData instanceof FormData ? fileOrFormData : new FormData();
    if (!(fileOrFormData instanceof FormData)) {
      formData.append('file', fileOrFormData);
    }
    return api.post('/project/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
  },
  analyze: (formData) => {
    return api.post('/project/analyze', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
  },
  analyzeGithub: (repoUrl) => {
    return api.post('/project/github', { repo_url: repoUrl });
  },
  getAnalysis: (analysisId) => {
    return api.get(`/project/analysis/${analysisId}`);
  },
  getIncidents: (analysisId) => {
    return api.get(`/project/incidents/${analysisId}`);
  },
  getLogs: (analysisId) => {
    return api.get(`/project/logs/${analysisId}`);
  }
};

// External monitoring API
export const externalAPI = {
  sendLog: (payload) => api.post('/external/logs', payload),
  sendMetrics: (payload) => api.post('/external/metrics', payload),
  sendError: (payload) => api.post('/external/errors', payload),
  getLiveFeed: (limit = 20) => api.get(`/external/feed?limit=${limit}`),
  getAlerts: (limit = 10) => api.get(`/external/alerts?limit=${limit}`),
  getSummary: () => api.get('/external/summary'),
};

// Health check
export const healthAPI = {
  check: () => api.get('/health'),
};

export default api;
