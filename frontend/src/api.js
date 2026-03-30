/**
 * Axios API client with JWT token management.
 */
import axios from 'axios';

const API_BASE = '/api';

const api = axios.create({
  baseURL: API_BASE,
  headers: { 'Content-Type': 'application/json' },
});

// Attach JWT token to every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('zigmar_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle 401 responses globally
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('zigmar_token');
      localStorage.removeItem('zigmar_user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// ── Auth ───────────────────────────────────────────────
export const authAPI = {
  login: (username, password) =>
    api.post('/auth/login', { username, password }),
  getProfile: () => api.get('/auth/me'),
  listUsers: () => api.get('/auth/users'),
  register: (data) => api.post('/auth/register', data),
};

// ── Aircraft ──────────────────────────────────────────
export const aircraftAPI = {
  list: (params) => api.get('/aircraft/', { params }),
  get: (id) => api.get(`/aircraft/${id}`),
  create: (data) => api.post('/aircraft/', data),
  update: (id, data) => api.put(`/aircraft/${id}`, data),
  delete: (id) => api.delete(`/aircraft/${id}`),
};

// ── Inspections ───────────────────────────────────────
export const inspectionAPI = {
  list: (params) => api.get('/inspections/', { params }),
  get: (id) => api.get(`/inspections/${id}`),
  create: (data) => api.post('/inspections/', data),
  update: (id, data) => api.put(`/inspections/${id}`, data),
  delete: (id) => api.delete(`/inspections/${id}`),
  uploadPhoto: (inspectionId, formData) =>
    api.post(`/inspections/${inspectionId}/photos`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }),
  listPhotos: (inspectionId) => api.get(`/inspections/${inspectionId}/photos`),
};

// ── Maintenance ───────────────────────────────────────
export const maintenanceAPI = {
  list: (params) => api.get('/maintenance/', { params }),
  get: (id) => api.get(`/maintenance/${id}`),
  create: (data) => api.post('/maintenance/', data),
  update: (id, data) => api.put(`/maintenance/${id}`, data),
  delete: (id) => api.delete(`/maintenance/${id}`),
};

// ── Reports ───────────────────────────────────────────
export const reportAPI = {
  list: () => api.get('/reports/'),
  get: (id) => api.get(`/reports/${id}`),
  create: (data) => api.post('/reports/', data),
  generate: (inspectionId) =>
    api.post('/reports/generate', { inspection_id: inspectionId }),
};

// ── Dashboard ─────────────────────────────────────────
export const dashboardAPI = {
  stats: () => api.get('/dashboard/stats'),
  defectStats: () => api.get('/dashboard/defect-stats'),
  recentInspections: () => api.get('/dashboard/recent-inspections'),
  maintenanceBacklog: () => api.get('/dashboard/maintenance-backlog'),
  technicianProductivity: () => api.get('/dashboard/technician-productivity'),
};

// ── AI ────────────────────────────────────────────────
export const aiAPI = {
  detect: (photoId) => api.post(`/ai/detect/${photoId}`),
  predict: (aircraftId) =>
    api.post('/ai/predict', { aircraft_id: aircraftId }),
  trainPredictive: () => api.post('/ai/train-predictive'),
};

export default api;
