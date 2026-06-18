import styled from 'styled-components'
import { theme } from '../styles/theme'
import { CheckCircle, XCircle, AlertCircle, Download, FileText, Sparkles } from 'lucide-react'

const PanelContainer = styled.div`
  display: flex;
  flex-direction: column;
  height: 100%;
  background: white;
  border-radius: ${theme.borderRadius.lg};
  overflow: hidden;
`

const PanelHeader = styled.div`
  padding: ${theme.spacing.lg};
  border-bottom: 1px solid ${theme.colors.border};
  background: ${theme.colors.surface};
`

const PanelTitle = styled.h2`
  font-size: 1.25rem;
  font-weight: 600;
  color: ${theme.colors.text};
  margin-bottom: ${theme.spacing.sm};
`

const PanelContent = styled.div`
  flex: 1;
  overflow-y: auto;
  padding: ${theme.spacing.lg};
`

const FileInfo = styled.div`
  margin-bottom: ${theme.spacing.xl};
  padding: ${theme.spacing.lg};
  background: ${theme.colors.surface};
  border-radius: ${theme.borderRadius.md};
`

const FileInfoLabel = styled.div`
  font-size: 0.875rem;
  color: ${theme.colors.textSecondary};
  margin-bottom: ${theme.spacing.xs};
`

const FileInfoValue = styled.div`
  font-size: 1rem;
  font-weight: 600;
  color: ${theme.colors.text};
`

const ScoreGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: ${theme.spacing.md};
  margin-bottom: ${theme.spacing.xl};
`

const ScoreCard = styled.div`
  padding: ${theme.spacing.lg};
  background: ${theme.colors.surface};
  border-radius: ${theme.borderRadius.md};
  border-left: 4px solid ${props => 
    props.score >= 85 ? theme.colors.success :
    props.score >= 60 ? theme.colors.warning :
    theme.colors.danger
  };
`

const ScoreLabel = styled.div`
  font-size: 0.875rem;
  color: ${theme.colors.textSecondary};
  margin-bottom: ${theme.spacing.xs};
`

const ScoreValue = styled.div`
  font-size: 1.5rem;
  font-weight: bold;
  color: ${props => 
    props.score >= 85 ? theme.colors.success :
    props.score >= 60 ? theme.colors.warning :
    theme.colors.danger
  };
`

const OverallScoreCard = styled.div`
  padding: ${theme.spacing.xl};
  background: ${props => 
    props.score >= 85 ? theme.colors.success + '10' :
    props.score >= 60 ? theme.colors.warning + '10' :
    theme.colors.danger + '10'
  };
  border-radius: ${theme.borderRadius.md};
  border: 2px solid ${props => 
    props.score >= 85 ? theme.colors.success :
    props.score >= 60 ? theme.colors.warning :
    theme.colors.danger
  };
  text-align: center;
  margin-bottom: ${theme.spacing.xl};
`

const OverallScoreValue = styled.div`
  font-size: 3rem;
  font-weight: bold;
  color: ${props => 
    props.score >= 85 ? theme.colors.success :
    props.score >= 60 ? theme.colors.warning :
    theme.colors.danger
  };
`

const StatusBadge = styled.div`
  display: inline-block;
  padding: ${theme.spacing.sm} ${theme.spacing.lg};
  border-radius: ${theme.borderRadius.md};
  font-size: 1rem;
  font-weight: 600;
  margin-top: ${theme.spacing.md};
  color: ${props => 
    props.status === 'PASS' ? theme.colors.success :
    props.status === 'REVIEW' ? theme.colors.warning :
    theme.colors.danger
  };
  background: ${props => 
    props.status === 'PASS' ? theme.colors.success + '20' :
    props.status === 'REVIEW' ? theme.colors.warning + '20' :
    theme.colors.danger + '20'
  };
`

const SectionTitle = styled.h3`
  font-size: 1.125rem;
  font-weight: 600;
  color: ${theme.colors.text};
  margin-bottom: ${theme.spacing.md};
  margin-top: ${theme.spacing.xl};
`

const ErrorList = styled.div`
  display: flex;
  flex-direction: column;
  gap: ${theme.spacing.sm};
`

const ErrorItem = styled.div`
  padding: ${theme.spacing.md};
  background: ${theme.colors.surface};
  border-radius: ${theme.borderRadius.md};
  border-left: 4px solid ${props => 
    props.severity === 'critical' ? theme.colors.danger :
    props.severity === 'major' ? theme.colors.warning :
    theme.colors.info
  };
`

const ErrorHeader = styled.div`
  display: flex;
  align-items: center;
  gap: ${theme.spacing.sm};
  margin-bottom: ${theme.spacing.xs};
`

const ErrorType = styled.div`
  font-weight: 600;
  color: ${theme.colors.text};
`

const ErrorPage = styled.div`
  font-size: 0.75rem;
  color: ${theme.colors.textSecondary};
  background: ${theme.colors.border};
  padding: ${theme.spacing.xs} ${theme.spacing.sm};
  border-radius: ${theme.borderRadius.sm};
`

const ErrorDetail = styled.div`
  font-size: 0.875rem;
  color: ${theme.colors.textSecondary};
  margin-bottom: ${theme.spacing.xs};
`

const ErrorSuggestion = styled.div`
  font-size: 0.875rem;
  color: ${theme.colors.primary};
  font-style: italic;
`

const Button = styled.button`
  display: flex;
  align-items: center;
  justify-content: center;
  gap: ${theme.spacing.sm};
  width: 100%;
  padding: ${theme.spacing.md} ${theme.spacing.lg};
  background: ${props => props.primary ? theme.colors.primary : theme.colors.surface};
  color: ${props => props.primary ? 'white' : theme.colors.text};
  border: ${props => props.primary ? 'none' : `1px solid ${theme.colors.border}`};
  border-radius: ${theme.borderRadius.md};
  font-size: 0.875rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
  margin-bottom: ${theme.spacing.md};
  
  &:hover {
    background: ${props => props.primary ? '#1d4ed8' : theme.colors.border};
  }
  
  &:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }
`

function AnalysisResultsPanel({ analysisData, onGenerateCorrected, onDownloadCorrected, correctedPdfAvailable }) {
  if (!analysisData) {
    return (
      <PanelContainer>
        <PanelContent>
          <div style={{ textAlign: 'center', color: theme.colors.textSecondary, marginTop: '2rem' }}>
            No analysis data available
          </div>
        </PanelContent>
      </PanelContainer>
    )
  }

  const {
    file_name,
    page_count,
    detected_languages,
    document_type,
    grammar_score,
    spelling_score,
    math_score,
    formatting_score,
    overall_score,
    status,
    grammar_result,
    formatting_result,
    math_result
  } = analysisData

  const grammarErrors = grammar_result?.errors || []
  const formattingErrors = formatting_result?.issues || []
  const mathErrors = math_result?.errors || []

  return (
    <PanelContainer>
      <PanelHeader>
        <PanelTitle>Analysis Results</PanelTitle>
      </PanelHeader>
      
      <PanelContent>
        <FileInfo>
          <FileInfoLabel>File</FileInfoLabel>
          <FileInfoValue>{file_name}</FileInfoValue>
        </FileInfo>

        <FileInfo>
          <FileInfoLabel>Pages</FileInfoLabel>
          <FileInfoValue>{page_count}</FileInfoValue>
        </FileInfo>

        <FileInfo>
          <FileInfoLabel>Detected Language</FileInfoLabel>
          <FileInfoValue>
            {detected_languages?.map(lang => lang.toUpperCase()).join(', ') || 'Unknown'}
          </FileInfoValue>
        </FileInfo>

        <FileInfo>
          <FileInfoLabel>Document Type</FileInfoLabel>
          <FileInfoValue>{document_type}</FileInfoValue>
        </FileInfo>

        <OverallScoreCard score={overall_score}>
          <OverallScoreValue score={overall_score}>{overall_score}%</OverallScoreValue>
          <StatusBadge status={status}>{status}</StatusBadge>
        </OverallScoreCard>

        <ScoreGrid>
          <ScoreCard score={grammar_score}>
            <ScoreLabel>Grammar</ScoreLabel>
            <ScoreValue score={grammar_score}>{grammar_score}%</ScoreValue>
          </ScoreCard>
          <ScoreCard score={spelling_score}>
            <ScoreLabel>Spelling</ScoreLabel>
            <ScoreValue score={spelling_score}>{spelling_score}%</ScoreValue>
          </ScoreCard>
          <ScoreCard score={math_score}>
            <ScoreLabel>Math Accuracy</ScoreLabel>
            <ScoreValue score={math_score}>{math_score}%</ScoreValue>
          </ScoreCard>
          <ScoreCard score={formatting_score}>
            <ScoreLabel>Formatting</ScoreLabel>
            <ScoreValue score={formatting_score}>{formatting_score}%</ScoreValue>
          </ScoreCard>
        </ScoreGrid>

        {grammarErrors.length > 0 && (
          <>
            <SectionTitle>Grammar Issues ({grammarErrors.length})</SectionTitle>
            <ErrorList>
              {grammarErrors.slice(0, 5).map((error, index) => (
                <ErrorItem key={index} severity="major">
                  <ErrorHeader>
                    <ErrorType>{error.error_type}</ErrorType>
                    {error.page_number && <ErrorPage>Page {error.page_number}</ErrorPage>}
                  </ErrorHeader>
                  <ErrorDetail>{error.original}</ErrorDetail>
                  {error.suggestion && <ErrorSuggestion>{error.suggestion}</ErrorSuggestion>}
                </ErrorItem>
              ))}
              {grammarErrors.length > 5 && (
                <div style={{ fontSize: '0.875rem', color: theme.colors.textSecondary, textAlign: 'center' }}>
                  ... and {grammarErrors.length - 5} more
                </div>
              )}
            </ErrorList>
          </>
        )}

        {formattingErrors.length > 0 && (
          <>
            <SectionTitle>Formatting Issues ({formattingErrors.length})</SectionTitle>
            <ErrorList>
              {formattingErrors.slice(0, 5).map((error, index) => (
                <ErrorItem key={index} severity="minor">
                  <ErrorHeader>
                    <ErrorType>{error.issue_type}</ErrorType>
                    {error.page_number && <ErrorPage>Page {error.page_number}</ErrorPage>}
                  </ErrorHeader>
                  <ErrorDetail>{error.description}</ErrorDetail>
                  {error.suggestion && <ErrorSuggestion>{error.suggestion}</ErrorSuggestion>}
                </ErrorItem>
              ))}
              {formattingErrors.length > 5 && (
                <div style={{ fontSize: '0.875rem', color: theme.colors.textSecondary, textAlign: 'center' }}>
                  ... and {formattingErrors.length - 5} more
                </div>
              )}
            </ErrorList>
          </>
        )}

        {mathErrors.length > 0 && (
          <>
            <SectionTitle>Mathematical Issues ({mathErrors.length})</SectionTitle>
            <ErrorList>
              {mathErrors.slice(0, 5).map((error, index) => (
                <ErrorItem key={index} severity="critical">
                  <ErrorHeader>
                    <ErrorType>Calculation Error</ErrorType>
                    {error.page_number && <ErrorPage>Page {error.page_number}</ErrorPage>}
                  </ErrorHeader>
                  <ErrorDetail>{error.expression}</ErrorDetail>
                  <ErrorSuggestion>Expected: {error.expected_result}</ErrorSuggestion>
                </ErrorItem>
              ))}
              {mathErrors.length > 5 && (
                <div style={{ fontSize: '0.875rem', color: theme.colors.textSecondary, textAlign: 'center' }}>
                  ... and {mathErrors.length - 5} more
                </div>
              )}
            </ErrorList>
          </>
        )}

        <SectionTitle>Actions</SectionTitle>
        <Button primary onClick={onGenerateCorrected}>
          <Sparkles size={16} />
          Generate Corrected PDF
        </Button>
        <Button onClick={onDownloadCorrected} disabled={!correctedPdfAvailable}>
          <Download size={16} />
          Download Corrected PDF
        </Button>
      </PanelContent>
    </PanelContainer>
  )
}

export default AnalysisResultsPanel
