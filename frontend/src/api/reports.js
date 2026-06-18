import api from './axios'

export const reportsAPI = {
  create: async (jobName) => {
    const response = await api.post('/api/v1/reports', { job_name: jobName })
    return response.data
  },
  
  list: async (params = {}) => {
    const response = await api.get('/api/v1/reports', { params })
    return response.data
  },
  
  get: async (id) => {
    const response = await api.get(`/api/v1/reports/${id}`)
    return response.data
  },
  
  delete: async (id) => {
    const response = await api.delete(`/api/v1/reports/${id}`)
    return response.data
  },
  
  uploadFile: async (reportId, file, fileType) => {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('file_type', fileType)
    
    const response = await api.post(`/api/v1/reports/${reportId}/upload`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },
  
  runQC: async (reportId) => {
    const response = await api.post(`/api/v1/reports/${reportId}/run`)
    return response.data
  },
  
  getStatus: async (reportId) => {
    const response = await api.get(`/api/v1/reports/${reportId}/status`)
    return response.data
  },
  
  exportJSON: async (reportId) => {
    const response = await api.get(`/api/v1/reports/${reportId}/export/json`)
    return response.data
  },
  
  exportPDF: async (reportId) => {
    const response = await api.get(`/api/v1/reports/${reportId}/export/pdf`, {
      responseType: 'blob',
    })
    return response.data
  },
  
  generateCorrectedPDF: async (reportId) => {
    const response = await api.post(`/api/v1/reports/${reportId}/generate-corrected-pdf`, {}, {
      responseType: 'blob',
    })
    return response.data
  },
}
