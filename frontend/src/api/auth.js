import api from './axios'

export const authAPI = {
  login: async (email, password) => {
    const response = await api.post('/api/v1/auth/login', { email, password })
    return response.data
  },
  
  register: async (email, password, role = 'crew') => {
    const response = await api.post('/api/v1/auth/register', {
      email,
      password,
      role,
    })
    return response.data
  },
  
  getMe: async () => {
    const response = await api.get('/api/v1/auth/me')
    return response.data
  },
}
