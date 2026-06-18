import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuth } from './store/authStore'
import Login from './pages/Login'
import Dashboard from './pages/Dashboard'
import NewReport from './pages/NewReport'
import ReportDetail from './pages/ReportDetail'
import SupervisorQueue from './pages/SupervisorQueue'

function ProtectedRoute({ children }) {
  const { user } = useAuth()
  if (!user) return <Navigate to="/login" />
  return children
}

function Router() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/" element={
        <ProtectedRoute>
          <Dashboard />
        </ProtectedRoute>
      } />
      <Route path="/reports/new" element={
        <ProtectedRoute>
          <NewReport />
        </ProtectedRoute>
      } />
      <Route path="/reports/:id" element={
        <ProtectedRoute>
          <ReportDetail />
        </ProtectedRoute>
      } />
      <Route path="/supervisor" element={
        <ProtectedRoute>
          <SupervisorQueue />
        </ProtectedRoute>
      } />
    </Routes>
  )
}

export default Router
