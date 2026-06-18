import styled from 'styled-components'
import { theme } from '../styles/theme'
import { CheckCircle, XCircle, AlertCircle } from 'lucide-react'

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
  font-size: 0.875rem;
`

const Td = styled.td`
  padding: ${theme.spacing.md};
  border-bottom: 1px solid ${theme.colors.border};
  color: ${theme.colors.text};
  font-size: 0.875rem;
`

const ResultIcon = styled.div`
  color: ${props => 
    props.result === 'PASS' ? theme.colors.success :
    props.result === 'FAIL' ? theme.colors.danger :
    theme.colors.warning
  };
`

const SeverityBadge = styled.span`
  padding: ${theme.spacing.xs} ${theme.spacing.sm};
  border-radius: ${theme.borderRadius.sm};
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
  
  ${props => props.severity === 'critical' && `
    background: ${theme.colors.danger}10;
    color: ${theme.colors.danger};
  `}
  
  ${props => props.severity === 'major' && `
    background: ${theme.colors.warning}10;
    color: ${theme.colors.warning};
  `}
  
  ${props => props.severity === 'minor' && `
    background: ${theme.colors.secondary}10;
    color: ${theme.colors.secondary};
  `}
`

function CheckTable({ checks, onOverride }) {
  return (
    <Table>
      <thead>
        <tr>
          <Th>Check Name</Th>
          <Th>Category</Th>
          <Th>Result</Th>
          <Th>Severity</Th>
          <Th>Weight</Th>
          <Th>Detail</Th>
        </tr>
      </thead>
      <tbody>
        {checks.map(check => (
          <tr key={check.id}>
            <Td>{check.check_name}</Td>
            <Td>{check.category}</Td>
            <Td>
              <ResultIcon result={check.result}>
                {check.result === 'PASS' ? <CheckCircle size={16} /> :
                 check.result === 'FAIL' ? <XCircle size={16} /> :
                 <AlertCircle size={16} />}
              </ResultIcon>
            </Td>
            <Td>
              <SeverityBadge severity={check.severity}>
                {check.severity}
              </SeverityBadge>
            </Td>
            <Td>{check.weight}</Td>
            <Td>{check.detail}</Td>
          </tr>
        ))}
      </tbody>
    </Table>
  )
}

export default CheckTable
