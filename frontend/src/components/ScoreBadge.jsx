import styled from 'styled-components'
import { theme } from '../styles/theme'

const Badge = styled.div`
  display: inline-flex;
  align-items: center;
  padding: ${theme.spacing.sm} ${theme.spacing.md};
  border-radius: ${theme.borderRadius.lg};
  font-weight: 600;
  font-size: 0.875rem;
  
  ${props => props.variant === 'pass' && `
    background: ${theme.colors.success}10;
    color: ${theme.colors.success};
    border: 1px solid ${theme.colors.success}30;
  `}
  
  ${props => props.variant === 'fail' && `
    background: ${theme.colors.danger}10;
    color: ${theme.colors.danger};
    border: 1px solid ${theme.colors.danger}30;
  `}
  
  ${props => props.variant === 'review' && `
    background: ${theme.colors.warning}10;
    color: ${theme.colors.warning};
    border: 1px solid ${theme.colors.warning}30;
  `}
`

function ScoreBadge({ score, variant }) {
  return (
    <Badge variant={variant}>
      {score.toFixed(1)}%
    </Badge>
  )
}

export default ScoreBadge
