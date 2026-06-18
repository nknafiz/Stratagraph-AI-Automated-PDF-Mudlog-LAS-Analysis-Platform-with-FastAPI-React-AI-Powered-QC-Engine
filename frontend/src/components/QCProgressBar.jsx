import styled from 'styled-components'
import { theme } from '../styles/theme'

const Container = styled.div`
  width: 100%;
`

const Bar = styled.div`
  width: 100%;
  height: 8px;
  background: ${theme.colors.border};
  border-radius: ${theme.borderRadius.lg};
  overflow: hidden;
`

const Progress = styled.div`
  height: 100%;
  background: ${theme.colors.primary};
  border-radius: ${theme.borderRadius.lg};
  transition: width 0.3s ease;
  width: ${props => props.progress}%;
`

const Status = styled.div`
  display: flex;
  justify-content: space-between;
  margin-top: ${theme.spacing.sm};
  font-size: 0.875rem;
  color: ${theme.colors.textSecondary};
`

function QCProgressBar({ progress, status }) {
  return (
    <Container>
      <Bar>
        <Progress progress={progress} />
      </Bar>
      <Status>
        <span>{status}</span>
        <span>{progress.toFixed(0)}%</span>
      </Status>
    </Container>
  )
}

export default QCProgressBar
