import api from './axios'

export const analyticsAPI = {
  getSummary: async () => {
    const response = await api.get('/api/v1/analytics/summary')
    return response.data
  },
  
  getTrends: async (days = 30) => {
    const response = await api.get('/api/v1/analytics/trends', { params: { days } })
    return response.data
  },
  
  getFailRates: async (days = 30) => {
    const response = await api.get('/api/v1/analytics/checks', { params: { days } })
    return response.data
  },
}
