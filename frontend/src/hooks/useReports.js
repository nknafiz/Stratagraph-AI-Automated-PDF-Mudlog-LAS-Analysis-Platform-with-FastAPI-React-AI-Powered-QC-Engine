import { useState, useEffect } from 'react'
import { reportsAPI } from '../api/reports'

export function useReports() {
  const [reports, setReports] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const loadReports = async (params = {}) => {
    try {
      setLoading(true)
      const data = await reportsAPI.list(params)
      setReports(data.reports)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to load reports')
    } finally {
      setLoading(false)
    }
  }

  const deleteReport = async (id) => {
    try {
      await reportsAPI.delete(id)
      setReports(reports.filter(r => r.id !== id))
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to delete report')
    }
  }

  useEffect(() => {
    loadReports()
  }, [])

  return {
    reports,
    loading,
    error,
    loadReports,
    deleteReport,
  }
}
