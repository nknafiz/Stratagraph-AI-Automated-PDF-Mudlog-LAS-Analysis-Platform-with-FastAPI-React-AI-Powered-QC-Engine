import { useState, useEffect } from 'react'
import styled from 'styled-components'
import { useNavigate } from 'react-router-dom'
import { theme } from '../styles/theme'
import { ArrowLeft, TrendingUp, AlertTriangle } from 'lucide-react'
import { analyticsAPI } from '../api/analytics'
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'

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

const Title = styled.h1`
  font-size: 1.5rem;
  color: ${theme.colors.text};
  margin-bottom: ${theme.spacing.xl};
`

const StatsGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: ${theme.spacing.lg};
  margin-bottom: ${theme.spacing.xl};
`

const StatCard = styled.div`
  background: white;
  padding: ${theme.spacing.xl};
  border-radius: ${theme.borderRadius.lg};
  box-shadow: ${theme.shadows.md};
`

const StatValue = styled.div`
  font-size: 2.5rem;
  font-weight: bold;
  color: ${theme.colors.primary};
`

const StatLabel = styled.div`
  font-size: 0.875rem;
  color: ${theme.colors.textSecondary};
  margin-top: ${theme.spacing.sm};
`

const ChartCard = styled.div`
  background: white;
  padding: ${theme.spacing.xl};
  border-radius: ${theme.borderRadius.lg};
  box-shadow: ${theme.shadows.md};
  margin-bottom: ${theme.spacing.xl};
`

const ChartTitle = styled.h2`
  font-size: 1.125rem;
  color: ${theme.colors.text};
  margin-bottom: ${theme.spacing.lg};
`

const Table = styled.table`
  width: 100%;
  border-collapse: collapse;
`

const Th = styled.th`
  padding: ${theme.spacing.md};
  text-align: left;
  border-bottom: 2px solid ${theme.colors.border};
  color: ${theme.colors.text};
  font-weight: 600;
`

const Td = styled.td`
  padding: ${theme.spacing.md};
  border-bottom: 1px solid ${theme.colors.border};
  color: ${theme.colors.text};
`

function SupervisorQueue() {
  const navigate = useNavigate()
  const [summary, setSummary] = useState(null)
  const [trends, setTrends] = useState([])
  const [failRates, setFailRates] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadAnalytics()
  }, [])

  const loadAnalytics = async () => {
    try {
      const [summaryData, trendsData, failRatesData] = await Promise.all([
        analyticsAPI.getSummary(),
        analyticsAPI.getTrends(30),
        analyticsAPI.getFailRates(30)
      ])
      setSummary(summaryData)
      setTrends(trendsData)
      setFailRates(failRatesData)
    } catch (err) {
      console.error('Failed to load analytics:', err)
    } finally {
      setLoading(false)
    }
  }

  if (loading) return <div style={{ padding: theme.spacing.xl }}>Loading analytics...</div>
  if (!summary) return <div style={{ padding: theme.spacing.xl }}>Failed to load analytics</div>

  return (
    <Container>
      <Header>
        <BackButton onClick={() => navigate('/')}>
          <ArrowLeft size={16} />
          Back to Dashboard
        </BackButton>
      </Header>

      <Content>
        <Title>Analytics Dashboard</Title>

        <StatsGrid>
          <StatCard>
            <StatValue>{summary.total_reports}</StatValue>
            <StatLabel>Total Reports</StatLabel>
          </StatCard>
          <StatCard>
            <StatValue>{summary.avg_score.toFixed(1)}%</StatValue>
            <StatLabel>Average Score</StatLabel>
          </StatCard>
          <StatCard>
            <StatValue style={{ color: theme.colors.success }}>{summary.pass_rate.toFixed(1)}%</StatValue>
            <StatLabel>Pass Rate</StatLabel>
          </StatCard>
          <StatCard>
            <StatValue style={{ color: theme.colors.danger }}>{summary.fail_rate.toFixed(1)}%</StatValue>
            <StatLabel>Fail Rate</StatLabel>
          </StatCard>
        </StatsGrid>

        <ChartCard>
          <ChartTitle>Score Trends (Last 30 Days)</ChartTitle>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={trends}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" />
              <YAxis />
              <Tooltip />
              <Line type="monotone" dataKey="avg_score" stroke={theme.colors.primary} strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard>
          <ChartTitle>Fail Rate by Check (Last 30 Days)</ChartTitle>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={failRates.slice(0, 10)}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="check_name" angle={-45} textAnchor="end" height={100} />
              <YAxis />
              <Tooltip />
              <Bar dataKey="fail_rate" fill={theme.colors.danger} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard>
          <ChartTitle>Top Failing Checks</ChartTitle>
          <Table>
            <thead>
              <tr>
                <Th>Check Name</Th>
                <Th>Category</Th>
                <Th>Total Runs</Th>
                <Th>Fail Count</Th>
                <Th>Fail Rate</Th>
              </tr>
            </thead>
            <tbody>
              {failRates.slice(0, 10).map((check, index) => (
                <tr key={index}>
                  <Td>{check.check_name}</Td>
                  <Td>{check.category}</Td>
                  <Td>{check.total_runs}</Td>
                  <Td>{check.fail_count}</Td>
                  <Td style={{ color: theme.colors.danger }}>{check.fail_rate.toFixed(1)}%</Td>
                </tr>
              ))}
            </tbody>
          </Table>
        </ChartCard>
      </Content>
    </Container>
  )
}

export default SupervisorQueue
