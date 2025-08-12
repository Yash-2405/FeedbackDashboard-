import axios from 'axios'
const API = axios.create({ baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000' })

export const uploadFile = (formData) => API.post('/upload/', formData, { headers: {'Content-Type':'multipart/form-data'} })
export const getAnalysis = (filename) => API.get(`/analysis/${filename}`)
