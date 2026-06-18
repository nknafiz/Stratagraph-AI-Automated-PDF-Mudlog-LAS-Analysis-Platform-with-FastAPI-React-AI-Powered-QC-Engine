import { useState, useEffect } from 'react'
import styled from 'styled-components'
import { useParams, useNavigate } from 'react-router-dom'
import { theme } from '../styles/theme'
import { ArrowLeft, Download, FileText, CheckCircle, XCircle, AlertCircle } from 'lucide-react'
import { reportsAPI } from '../api/reports'

const Container = styled.div`
  min-height: 100vh;
  background: ${theme.colors.surface};
`

const Header = styled.header`
  background: white;
  padding: ${theme.spacing.lg} ${theme.spacing.xl};
  box-shadow: ${theme.shadows.sm};
`

const BackButton = styled.button`
  display: flex;
  align-items: center;
  gap: ${theme.spacing.sm};
  background: none;
  border: none;
  color: ${theme.colors.textSecondary};
  cursor: pointer;
  font-size: 0.875rem;
  
  &:hover {
    color: ${theme.colors.text};
  }
`

const Content = styled.main`
  padding: ${theme.spacing.xl};
  max-width: 1200px;
  margin: 0 auto;
`

const Card = styled.div`
  background: white;
  padding: ${theme.spacing.xl};
  border-radius: ${theme.borderRadius.lg};
  box-shadow: ${theme.shadows.md};
  margin-bottom: ${theme.spacing.lg};
`

const Title = styled.h1`
  font-size: 1.5rem;
  color: ${theme.colors.text};
  margin-bottom: ${theme.spacing.lg};
`

const ScoreCard = styled.div`
  background: ${props => 
    props.score >= 85 ? theme.colors.success + '10' :
    props.score >= 60 ? theme.colors.warning + '10' :
    theme.colors.danger + '10'
  };
  border: 2px solid ${props => 
    props.score >= 85 ? theme.colors.success :
    props.score >= 60 ? theme.colors.warning :
    theme.colors.danger
  };
  border-radius: ${theme.borderRadius.lg};
  padding: ${theme.spacing.xl};
  text-align: center;
  margin-bottom: ${theme.spacing.xl};
`

const ScoreValue = styled.div`
  font-size: 4rem;
  font-weight: bold;
  color: ${props => 
    props.score >= 85 ? theme.colors.success :
    props.score >= 60 ? theme.colors.warning :
    theme.colors.danger
  };
`

const Verdict = styled.div`
  font-size: 1.5rem;
  font-weight: 600;
  margin-top: ${theme.spacing.md};
  color: ${theme.colors.text};
`

const StatsGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: ${theme.spacing.lg};
  margin-bottom: ${theme.spacing.xl};
`

const StatCard = styled.div`
  background: ${theme.colors.surface};
  padding: ${theme.spacing.lg};
  border-radius: ${theme.borderRadius.lg};
  text-align: center;
`

const StatValue = styled.div`
  font-size: 2rem;
  font-weight: bold;
  color: ${theme.colors.text};
`

const StatLabel = styled.div`
  font-size: 0.875rem;
  color: ${theme.colors.textSecondary};
  margin-top: ${theme.spacing.sm};
`

const CheckList = styled.div`
  display: flex;
  flex-direction: column;
  gap: ${theme.spacing.md};
`

const CheckItem = styled.div`
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: ${theme.spacing.md};
  background: ${theme.colors.surface};
  border-radius: ${theme.borderRadius.md};
  border-left: 4px solid ${props => 
    props.result === 'PASS' ? theme.colors.success :
    props.result === 'FAIL' ? theme.colors.danger :
    theme.colors.warning
  };
`

const CheckInfo = styled.div`
  display: flex;
  align-items: center;
  gap: ${theme.spacing.md};
`

const CheckIcon = styled.div`
  color: ${props => 
    props.result === 'PASS' ? theme.colors.success :
    props.result === 'FAIL' ? theme.colors.danger :
    theme.colors.warning
  };
`

const CheckName = styled.div`
  font-weight: 600;
  color: ${theme.colors.text};
`

const CheckDetail = styled.div`
  font-size: 0.875rem;
  color: ${theme.colors.textSecondary};
  margin-top: ${theme.spacing.xs};
`

const Button = styled.button`
  display: flex;
  align-items: center;
  gap: ${theme.spacing.sm};
  padding: ${theme.spacing.md} ${theme.spacing.lg};
  background: ${theme.colors.primary};
  color: white;
  border: none;
  border-radius: ${theme.borderRadius.md};
  font-size: 0.875rem;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;
  
  &:hover {
    background: #1d4ed8;
  }
  
  ${props => props.secondary && `
    background: ${theme.colors.surface};
    color: ${theme.colors.text};
    border: 1px solid ${theme.colors.border};
    
    &:hover {
      background: ${theme.colors.border};
    }
  `}
`

function ReportDetail() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [report, setReport] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    loadReport()
  }, [id])

  const loadReport = async () => {
    try {
      const data = await reportsAPI.get(id)
      setReport(data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to load report')
    } finally {
      setLoading(false)
    }
  }

  const handleExportJSON = async () => {
    try {
      const data = await reportsAPI.exportJSON(id)
      const blob = new Blob([data], { type: 'application/json' })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `qc_report_${id}.json`
      a.click()
    } catch (err) {
      setError('Failed to export JSON')
    }
  }

  const handleExportPDF = async () => {
    try {
      const data = await reportsAPI.exportPDF(id)
      const url = URL.createObjectURL(data)
      const a = document.createElement('a')
      a.href = url
      a.download = `qc_report_${id}.pdf`
      a.click()
    } catch (err) {
      setError('Failed to export PDF')
    }
  }

  if (loading) return <div style={{ padding: theme.spacing.xl }}>Loading...</div>
  if (error) return <div style={{ padding: theme.spacing.xl, color: theme.colors.danger }}>{error}</div>
  if (!report) return null

  const passedChecks = report.qc_checks.filter(c => c.result === 'PASS').length
  const failedChecks = report.qc_checks.filter(c => c.result === 'FAIL').length
  const reviewChecks = report.qc_checks.filter(c => c.result === 'REVIEW').length

  return (
    <Container>
      <Header>
        <BackButton onClick={() => navigate('/')}>
          <ArrowLeft size={16} />
          Back to Dashboard
        </BackButton>
      </Header>

      <Content>
        <Card>
          <Title>{report.job_name}</Title>

          {report.status === 'complete' && report.score !== null ? (
            <>
              <ScoreCard score={report.score}>
                <ScoreValue score={report.score}>{report.score.toFixed(1)}%</ScoreValue>
                <Verdict>{report.verdict}</Verdict>
              </ScoreCard>

              <StatsGrid>
                <StatCard>
                  <StatValue>{report.qc_checks.length}</StatValue>
                  <StatLabel>Total Checks</StatLabel>
                </StatCard>
                <StatCard>
                  <StatValue style={{ color: theme.colors.success }}>{passedChecks}</StatValue>
                  <StatLabel>Passed</StatLabel>
                </StatCard>
                <StatCard>
                  <StatValue style={{ color: theme.colors.danger }}>{failedChecks}</StatValue>
                  <StatLabel>Failed</StatLabel>
                </StatCard>
                <StatCard>
                  <StatValue style={{ color: theme.colors.warning }}>{reviewChecks}</StatValue>
                  <StatLabel>Review</StatLabel>
                </StatCard>
              </StatsGrid>

              <div style={{ display: 'flex', gap: theme.spacing.md, marginBottom: theme.spacing.xl }}>
                <Button onClick={handleExportJSON}>
                  <FileText size={16} />
                  Export JSON
                </Button>
                <Button onClick={handleExportPDF}>
                  <Download size={16} />
                  Export PDF
                </Button>
              </div>

              <h2 style={{ fontSize: '1.125rem', color: theme.colors.text, marginBottom: theme.spacing.md }}>
                Check Results
              </h2>
              <CheckList>
                {report.qc_checks.map(check => (
                  <CheckItem key={check.id} result={check.result}>
                    <CheckInfo>
                      <CheckIcon result={check.result}>
                        {check.result === 'PASS' ? <CheckCircle size={20} /> :
                         check.result === 'FAIL' ? <XCircle size={20} /> :
                         <AlertCircle size={20} />}
                      </CheckIcon>
                      <div>
                        <CheckName>{check.check_name}</CheckName>
                        <CheckDetail>{check.detail}</CheckDetail>
                      </div>
                    </CheckInfo>
                    {check.is_overridden && (
                      <span style={{ fontSize: '0.75rem', color: theme.colors.warning }}>
                        Overridden
                      </span>
                    )}
                  </CheckItem>
                ))}
              </CheckList>
            </>
          ) : (
            <div style={{ textAlign: 'center', padding: theme.spacing.xl }}>
              <p>Report status: {report.status}</p>
              <p style={{ color: theme.colors.textSecondary }}>
                {report.status === 'processing' ? 'QC is running...' : 'Waiting for files...'}
              </p>
            </div>
          )}
        </Card>
      </Content>
    </Container>
  )
}

export default ReportDetail
