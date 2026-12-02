import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' },
})

export const searchJobs = (payload) => api.post('/jobs/search', payload).then(r => r.data)
export const getApplications = (status) => api.get('/jobs/applications', { params: status ? { status } : {} }).then(r => r.data)
export const applyToJob = (jobId, payload) => api.post(`/jobs/apply/${jobId}`, payload).then(r => r.data)
export const updateStatus = (jobId, payload) => api.patch(`/jobs/applications/${jobId}/status`, payload).then(r => r.data)
export const getStats = () => api.get('/jobs/stats').then(r => r.data)
export const getLlmUsage = () => api.get('/jobs/llm-usage').then(r => r.data)
