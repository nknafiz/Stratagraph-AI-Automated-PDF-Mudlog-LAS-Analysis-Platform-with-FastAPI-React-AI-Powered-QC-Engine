import api from './axios'

export const overridesAPI = {
  override: async (checkId, comment) => {
    const response = await api.patch(`/api/v1/checks/${checkId}/override`, {
      override_comment: comment,
    })
    return response.data
  },
  
  getAudit: async (reportId) => {
    const response = await api.get(`/api/v1/reports/${reportId}/audit`)
    return response.data
  },
}
