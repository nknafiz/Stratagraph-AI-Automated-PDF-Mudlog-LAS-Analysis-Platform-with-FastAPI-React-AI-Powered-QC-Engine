import { useAuth as useAuthStore } from '../store/authStore'
import { authAPI } from '../api/auth'
import { useNavigate } from 'react-router-dom'

export function useAuth() {
  const { user, token, setAuth, logout } = useAuthStore()
  const navigate = useNavigate()

  const login = async (email, password) => {
    try {
      const data = await authAPI.login(email, password)
      setAuth(data.user, data.access_token)
      return { success: true }
    } catch (error) {
      return { success: false, error: error.response?.data?.detail || 'Login failed' }
    }
  }

  const register = async (email, password, role = 'crew') => {
    try {
      await authAPI.register(email, password, role)
      return { success: true }
    } catch (error) {
      return { success: false, error: error.response?.data?.detail || 'Registration failed' }
    }
  }

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return {
    user,
    token,
    login,
    register,
    logout: handleLogout,
    isAuthenticated: !!token,
    isSupervisor: user?.role === 'supervisor',
  }
}
