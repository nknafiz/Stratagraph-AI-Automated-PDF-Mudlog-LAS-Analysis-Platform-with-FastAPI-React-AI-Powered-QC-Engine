import styled from 'styled-components'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../store/authStore'
import { theme } from '../styles/theme'
import { Plus, LogOut, BarChart3, FileText, CheckCircle, XCircle, AlertCircle } from 'lucide-react'
import { useEffect, useState } from 'react'
import { reportsAPI } from '../api/reports'

const Container = styled.div`
  min-height: 100vh;
  background: ${theme.colors.surface};
`

const Header = styled.header`
  background: white;
  padding: ${theme.spacing.lg} ${theme.spacing.xl};
  box-shadow: ${theme.shadows.sm};
  display: flex;
  justify-content: space-between;
  align-items: center;
`

const Title = styled.h1`
  font-size: 1.5rem;
  color: ${theme.colors.text};
`

const HeaderActions = styled.div`
  display: flex;
  gap: ${theme.spacing.md};
`

const Button = styled.button`
  display: flex;
  align-items: center;
  gap: ${theme.spacing.sm};
  padding: ${theme.spacing.sm} ${theme.spacing.md};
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

const Content = styled.main`
  padding: ${theme.spacing.xl};
  max-width: 1200px;
  margin: 0 auto;
`

const WelcomeSection = styled.div`
  background: white;
  padding: ${theme.spacing.xl};
  border-radius: ${theme.borderRadius.lg};
  box-shadow: ${theme.shadows.md};
  margin-bottom: ${theme.spacing.xl};
`

const WelcomeTitle = styled.h2`
  font-size: 1.25rem;
  color: ${theme.colors.text};
  margin-bottom: ${theme.spacing.md};
`

const WelcomeText = styled.p`
  color: ${theme.colors.textSecondary};
  line-height: 1.6;
`

const QuickActions = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: ${theme.spacing.lg};
  margin-top: ${theme.spacing.xl};
`

const ActionCard = styled.div`
  background: white;
  padding: ${theme.spacing.lg};
  border-radius: ${theme.borderRadius.lg};
  box-shadow: ${theme.shadows.md};
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: ${theme.shadows.lg};
  }
`

const ActionIcon = styled.div`
  width: 48px;
  height: 48px;
  background: ${theme.colors.primary}20;
  border-radius: ${theme.borderRadius.lg};
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: ${theme.spacing.md};
  color: ${theme.colors.primary};
`

const ActionTitle = styled.h3`
  font-size: 1rem;
  color: ${theme.colors.text};
  margin-bottom: ${theme.spacing.sm};
`

const ActionDescription = styled.p`
  font-size: 0.875rem;
  color: ${theme.colors.textSecondary};
`

const ReportsSection = styled.div`
  background: white;
  padding: ${theme.spacing.xl};
  border-radius: ${theme.borderRadius.lg};
  box-shadow: ${theme.shadows.md};
  margin-top: ${theme.spacing.xl};
`

const SectionTitle = styled.h2`
  font-size: 1.25rem;
  color: ${theme.colors.text};
  margin-bottom: ${theme.spacing.lg};
`

const ReportsGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: ${theme.spacing.lg};
`

const ReportCard = styled.div`
  background: ${theme.colors.surface};
  border: 1px solid ${theme.colors.border};
  border-radius: ${theme.borderRadius.lg};
  padding: ${theme.spacing.lg};
  cursor: pointer;
  transition: all 0.2s;
  
  &:hover {
    border-color: ${theme.colors.primary};
    box-shadow: ${theme.shadows.md};
  }
`

const ReportHeader = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: ${theme.spacing.md};
`

const ReportTitle = styled.h3`
  font-size: 1rem;
  color: ${theme.colors.text};
  margin: 0;
`

const ReportDate = styled.span`
  font-size: 0.75rem;
  color: ${theme.colors.textSecondary};
`

const ScoreBadge = styled.div`
  display: flex;
  align-items: center;
  gap: ${theme.spacing.xs};
  padding: ${theme.spacing.xs} ${theme.spacing.sm};
  border-radius: ${theme.borderRadius.md};
  font-size: 0.875rem;
  font-weight: 600;
  
  ${props => props.pass && `
    background: #dcfce7;
    color: #166534;
  `}
  
  ${props => props.fail && `
    background: #fee2e2;
    color: #991b1b;
  `}
  
  ${props => props.review && `
    background: #fef3c7;
    color: #92400e;
  `}
  
  ${props => props.pending && `
    background: #e5e7eb;
    color: #374151;
  `}
`

const StatusBadge = styled.div`
  display: flex;
  align-items: center;
  gap: ${theme.spacing.xs};
  font-size: 0.75rem;
  color: ${theme.colors.textSecondary};
  margin-top: ${theme.spacing.sm};
`

const ReportMeta = styled.div`
  margin-top: ${theme.spacing.md};
  padding-top: ${theme.spacing.md};
  border-top: 1px solid ${theme.colors.border};
`

const MetaItem = styled.div`
  display: flex;
  justify-content: space-between;
  font-size: 0.875rem;
  margin-bottom: ${theme.spacing.xs};
  
  &:last-child {
    margin-bottom: 0;
  }
`

const MetaLabel = styled.span`
  color: ${theme.colors.textSecondary};
`

const MetaValue = styled.span`
  font-weight: 500;
  color: ${theme.colors.text};
`

const LoadingSpinner = styled.div`
  display: flex;
  justify-content: center;
  align-items: center;
  padding: ${theme.spacing.xl};
`

const EmptyState = styled.div`
  text-align: center;
  padding: ${theme.spacing.xl};
  color: ${theme.colors.textSecondary};
`

function Dashboard() {
  const navigate = useNavigate()
  const { user, logout } = useAuth()
  const [reports, setReports] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadReports()
  }, [])

  const loadReports = async () => {
    try {
      const data = await reportsAPI.list()
      setReports(data.reports || [])
    } catch (error) {
      console.error('Failed to load reports:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  const getScoreColor = (score) => {
    if (score >= 85) return 'pass'
    if (score >= 60) return 'review'
    return 'fail'
  }

  const getStatusIcon = (status) => {
    switch (status) {
      case 'complete':
        return <CheckCircle size={16} />
      case 'failed':
        return <XCircle size={16} />
      case 'processing':
        return <AlertCircle size={16} />
      default:
        return <FileText size={16} />
    }
  }

  return (
    <Container>
      <Header>
        <Title>Stratagraph QC Platform</Title>
        <HeaderActions>
          {user?.role === 'supervisor' && (
            <Button secondary onClick={() => navigate('/supervisor')}>
              <BarChart3 size={16} />
              Analytics
            </Button>
          )}
          <Button onClick={() => navigate('/reports/new')}>
            <Plus size={16} />
            New Report
          </Button>
          <Button secondary onClick={handleLogout}>
            <LogOut size={16} />
            Logout
          </Button>
        </HeaderActions>
      </Header>

      <Content>
        <WelcomeSection>
          <WelcomeTitle>Welcome, {user?.email}</WelcomeTitle>
          <WelcomeText>
            You are logged in as a <strong>{user?.role}</strong>. 
            {user?.role === 'crew' 
              ? ' Upload your oilfield documents to run quality control checks.'
              : ' Review QC reports and override check results as needed.'}
          </WelcomeText>
        </WelcomeSection>

        <QuickActions>
          <ActionCard onClick={() => navigate('/reports/new')}>
            <ActionIcon>
              <Plus size={24} />
            </ActionIcon>
            <ActionTitle>Create New Report</ActionTitle>
            <ActionDescription>Upload Daily Reports, Mudlogs, and LAS files for QC analysis</ActionDescription>
          </ActionCard>

          {user?.role === 'supervisor' && (
            <ActionCard onClick={() => navigate('/supervisor')}>
              <ActionIcon>
                <BarChart3 size={24} />
              </ActionIcon>
              <ActionTitle>Analytics Dashboard</ActionTitle>
              <ActionDescription>View QC trends, fail rates, and overall statistics</ActionDescription>
            </ActionCard>
          )}
        </QuickActions>

        <ReportsSection>
          <SectionTitle>Your Reports</SectionTitle>
          {loading ? (
            <LoadingSpinner>Loading reports...</LoadingSpinner>
          ) : reports.length === 0 ? (
            <EmptyState>
              <FileText size={48} style={{ margin: '0 auto 1rem', opacity: 0.5 }} />
              <p>No reports yet. Create your first report to get started.</p>
            </EmptyState>
          ) : (
            <ReportsGrid>
              {reports.map(report => (
                <ReportCard key={report.id} onClick={() => navigate(`/reports/${report.id}`)}>
                  <ReportHeader>
                    <ReportTitle>{report.job_name}</ReportTitle>
                    <ReportDate>{new Date(report.created_at).toLocaleDateString()}</ReportDate>
                  </ReportHeader>
                  
                  <ScoreBadge 
                    pass={report.score !== null && getScoreColor(report.score) === 'pass'}
                    fail={report.score !== null && getScoreColor(report.score) === 'fail'}
                    review={report.score !== null && getScoreColor(report.score) === 'review'}
                    pending={report.score === null}
                  >
                    {report.score !== null ? `${report.score.toFixed(1)}%` : 'Pending'}
                  </ScoreBadge>
                  
                  <StatusBadge>
                    {getStatusIcon(report.status)}
                    <span style={{ marginLeft: '4px' }}>{report.status.toUpperCase()}</span>
                  </StatusBadge>
                  
                  <ReportMeta>
                    <MetaItem>
                      <MetaLabel>Verdict:</MetaLabel>
                      <MetaValue>{report.verdict || 'N/A'}</MetaValue>
                    </MetaItem>
                    <MetaItem>
                      <MetaLabel>Status:</MetaLabel>
                      <MetaValue>{report.status}</MetaValue>
                    </MetaItem>
                  </ReportMeta>
                </ReportCard>
              ))}
            </ReportsGrid>
          )}
        </ReportsSection>
      </Content>
    </Container>
  )
}

export default Dashboard
