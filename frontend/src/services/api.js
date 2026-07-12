import axios from 'axios'
import { useAuthStore } from '../store/authStore'
import toast from 'react-hot-toast'

const BASE_URL = import.meta.env.VITE_API_URL || '/api/v1'

const api = axios.create({
  baseURL: BASE_URL,
  timeout: 30000,
})

// Attach JWT on every request
api.interceptors.request.use(config => {
  const token = useAuthStore.getState().token
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// Handle 401 — logout, but don't hijack login/register requests
api.interceptors.response.use(
  res => res,
  err => {
    const url = err.config?.url || ''
    const isAuthEndpoint = url.includes('/auth/login') || url.includes('/auth/register') || url.includes('/auth/refresh')

    if (err.response?.status === 401 && !isAuthEndpoint) {
      useAuthStore.getState().logout()
      window.location.href = '/login'
    }
    return Promise.reject(err)
  }
)

// ── Auth ────────────────────────────────────────────────────
export const authAPI = {
  login:    (email, password = null, googleId = null, provider = 'local') => api.post('/auth/login', { email, password, google_id: googleId, provider }),
  register: (data)            => api.post('/auth/register', data),
  me:       ()                => api.get('/auth/me'),
  logout:   ()                => api.post('/auth/logout'),
}

// ── Chat ────────────────────────────────────────────────────
export const chatAPI = {
  send: (message, sessionId, language = 'en', context = null) =>
    api.post('/chat/', { message, session_id: sessionId, language, context, include_history: true }),

  sendMultiAgent: (message, sessionId, language = 'en') =>
    api.post('/chat/multi-agent', { message, session_id: sessionId, language, include_history: true }),

  getHistory: (sessionId, limit = 50) =>
    api.get(`/chat/history/${sessionId}`, { params: { limit } }),

  getSessions: () => api.get('/chat/sessions'),

  deleteSession: (sessionId) => api.delete(`/chat/sessions/${sessionId}`),
}

// ── Farmer ──────────────────────────────────────────────────
export const farmerAPI = {
  getProfile:    ()       => api.get('/farmers/profile'),
  updateProfile: (data)   => api.put('/farmers/profile', data),
  getDashboard:  ()       => api.get('/farmers/dashboard'),
  getAnalytics:  ()       => api.get('/farmers/analytics'),
}

// ── Weather ─────────────────────────────────────────────────
export const weatherAPI = {
  getCurrent: (lat, lon, location) =>
    api.get('/weather/current', { params: { latitude: lat, longitude: lon, location } }),
  getForecast: (location, crop) =>
    api.get('/weather/forecast', { params: { location, crop } }),
}

// ── Disease ─────────────────────────────────────────────────
export const diseaseAPI = {
  detectFromImage: (cropName, imageFile) => {
    const form = new FormData()
    form.append('image', imageFile)
    return api.post(`/disease/detect?crop_name=${cropName}`, form, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 60000,
    })
  },
  diagnoseSymptoms: (symptoms, cropName) =>
    api.post('/disease/symptoms', { symptoms, crop_name: cropName }),
}

// ── Crops ────────────────────────────────────────────────────
export const cropsAPI = {
  recommend: (params)   => api.post('/crops/recommend', params),
  fertilizer: (params)  => api.post('/crops/fertilizer', params),
  irrigation: (params)  => api.post('/crops/irrigation', params),
}

// ── Market ───────────────────────────────────────────────────
export const marketAPI = {
  getPrices: (crop, state) => api.get('/market/prices', { params: { crop, state } }),
  getMSP:    ()             => api.get('/market/msp'),
}

// ── Schemes ──────────────────────────────────────────────────
export const schemesAPI = {
  getAll:           (category) => api.get('/schemes/', { params: { category } }),
  checkEligibility: (params)   => api.post('/schemes/eligibility', params),
}

// ── Soil ─────────────────────────────────────────────────────
export const soilAPI = {
  analyze:    (params) => api.post('/soil/analyze', params),
  getHistory: ()       => api.get('/soil/history'),
}

export default api
