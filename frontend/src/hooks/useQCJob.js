import { useState, useEffect } from 'react'
import { reportsAPI } from '../api/reports'

export function useQCJob(reportId) {
  const [status, setStatus] = useState('pending')
  const [progress, setProgress] = useState(0)
  const [score, setScore] = useState(null)
  const [verdict, setVerdict] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    if (!reportId) return

    const pollStatus = async () => {
      try {
        const data = await reportsAPI.getStatus(reportId)
        setStatus(data.status)
        setProgress(data.progress)
        setScore(data.score)
        setVerdict(data.verdict)
        
        if (data.status === 'complete' || data.status === 'failed') {
          setLoading(false)
        } else {
          // Continue polling
          setTimeout(pollStatus, 2000)
        }
      } catch (err) {
        setError(err.response?.data?.detail || 'Failed to get status')
        setLoading(false)
      }
    }

    pollStatus()
  }, [reportId])

  const runQC = async () => {
    try {
      await reportsAPI.runQC(reportId)
      setLoading(true)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to run QC')
    }
  }

  return {
    status,
    progress,
    score,
    verdict,
    loading,
    error,
    runQC,
  }
}
