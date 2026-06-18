import { useState, useEffect } from 'react'
import styled from 'styled-components'
import { useParams, useNavigate } from 'react-router-dom'
import { theme } from '../styles/theme'
import { ArrowLeft, Upload } from 'lucide-react'
import { reportsAPI } from '../api/reports'
import PDFViewer from '../components/PDFViewer'
import AnalysisResultsPanel from '../components/AnalysisResultsPanel'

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
  height: calc(100vh - 70px);
  display: flex;
  gap: ${theme.spacing.xl};
`

const LeftPanel = styled.div`
  flex: 1;
  background: white;
  border-radius: ${theme.borderRadius.lg};
  box-shadow: ${theme.shadows.md};
  overflow: hidden;
  display: flex;
  flex-direction: column;
`

const RightPanel = styled.div`
  width: 400px;
  background: white;
  border-radius: ${theme.borderRadius.lg};
  box-shadow: ${theme.shadows.md};
  overflow: hidden;
  display: flex;
  flex-direction: column;
`

const UploadArea = styled.div`
  padding: ${theme.spacing.xl};
  text-align: center;
  border: 2px dashed ${theme.colors.border};
  border-radius: ${theme.borderRadius.lg};
  margin: ${theme.spacing.xl};
  cursor: pointer;
  
  &:hover {
    border-color: ${theme.colors.primary};
    background: ${theme.colors.primary}5;
  }
`

const UploadIcon = styled.div`
  margin-bottom: ${theme.spacing.md};
  color: ${theme.colors.textSecondary};
`

const UploadText = styled.div`
  color: ${theme.colors.textSecondary};
  margin-bottom: ${theme.spacing.sm};
`

const UploadButton = styled.button`
  padding: ${theme.spacing.md} ${theme.spacing.lg};
  background: ${theme.colors.primary};
  color: white;
  border: none;
  border-radius: ${theme.borderRadius.md};
  cursor: pointer;
  font-weight: 600;
  
  &:hover {
    background: #1d4ed8;
  }
`

const HiddenInput = styled.input`
  display: none;
`

function PDFAnalysis() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [report, setReport] = useState(null)
  const [pdfFile, setPdfFile] = useState(null)
  const [analysisData, setAnalysisData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [correctedPdfAvailable, setCorrectedPdfAvailable] = useState(false)

  useEffect(() => {
    loadReport()
  }, [id])

  const loadReport = async () => {
    try {
      const data = await reportsAPI.get(id)
      setReport(data)
      
      // Load PDF file
      if (data.files && data.files.length > 0) {
        const pdfFileData = data.files.find(f => f.file_type === 'general_pdf' || f.file_type === 'daily_report')
        if (pdfFileData) {
          // In production, you would download the actual PDF file
          // For now, we'll use a placeholder
          setPdfFile(pdfFileData)
        }
      }
      
      // Extract analysis data from QC checks
      if (data.qc_checks) {
        const analysis = extractAnalysisData(data)
        setAnalysisData(analysis)
      }
      
    } catch (err) {
      console.error('Failed to load report:', err)
    } finally {
      setLoading(false)
    }
  }

  const extractAnalysisData = (reportData) => {
    // Extract analysis data from QC checks
    const grammarCheck = reportData.qc_checks.find(c => c.check_name === 'GrammarSpellingCheck')
    const formattingCheck = reportData.qc_checks.find(c => c.check_name === 'FormattingCheck')
    const mathCheck = reportData.qc_checks.find(c => c.check_name === 'MathematicalValidationCheck')
    
    return {
      file_name: reportData.files?.[0]?.original_filename || 'Unknown',
      page_count: reportData.files?.[0]?.page_count || 1,
      detected_languages: ['en'],
      document_type: 'Technical Document',
      grammar_score: grammarCheck?.metadata?.accuracy || 0,
      spelling_score: grammarCheck?.metadata?.accuracy || 0,
      math_score: mathCheck?.metadata?.accuracy || 0,
      formatting_score: formattingCheck?.metadata?.accuracy || 0,
      overall_score: reportData.score || 0,
      status: reportData.verdict || 'PENDING',
      grammar_result: grammarCheck?.metadata || {},
      formatting_result: formattingCheck?.metadata || {},
      math_result: mathCheck?.metadata || {}
    }
  }

  const handleFileUpload = (e) => {
    const file = e.target.files[0]
    if (file && file.type === 'application/pdf') {
      const fileUrl = URL.createObjectURL(file)
      setPdfFile(fileUrl)
    }
  }

  const handleGenerateCorrected = async () => {
    try {
      const blob = await reportsAPI.generateCorrectedPDF(id)
      const url = URL.createObjectURL(blob)
      setCorrectedPdfAvailable(true)
      // Auto-download the corrected PDF
      const a = document.createElement('a')
      a.href = url
      a.download = `corrected_${report.files?.[0]?.original_filename || 'document.pdf'}`
      a.click()
    } catch (err) {
      console.error('Failed to generate corrected PDF:', err)
    }
  }

  const handleDownloadCorrected = async () => {
    try {
      const blob = await reportsAPI.generateCorrectedPDF(id)
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `corrected_${report.files?.[0]?.original_filename || 'document.pdf'}`
      a.click()
    } catch (err) {
      console.error('Failed to download corrected PDF:', err)
    }
  }

  if (loading) {
    return (
      <Container>
        <Header>
          <BackButton onClick={() => navigate('/')}>
            <ArrowLeft size={16} />
            Back to Dashboard
          </BackButton>
        </Header>
        <Content>
          <div style={{ textAlign: 'center', marginTop: '2rem' }}>Loading...</div>
        </Content>
      </Container>
    )
  }

  return (
    <Container>
      <Header>
        <BackButton onClick={() => navigate('/')}>
          <ArrowLeft size={16} />
          Back to Dashboard
        </BackButton>
      </Header>

      <Content>
        <LeftPanel>
          {pdfFile ? (
            <PDFViewer 
              pdfFile={pdfFile} 
              errors={[
                ...(analysisData?.grammar_result?.errors || []),
                ...(analysisData?.formatting_result?.issues || []),
                ...(analysisData?.math_result?.errors || [])
              ]}
            />
          ) : (
            <UploadArea>
              <UploadIcon>
                <Upload size={48} />
              </UploadIcon>
              <UploadText>Upload PDF to analyze</UploadText>
              <UploadButton onClick={() => document.getElementById('pdf-upload').click()}>
                Select PDF File
              </UploadButton>
              <HiddenInput
                id="pdf-upload"
                type="file"
                accept=".pdf"
                onChange={handleFileUpload}
              />
            </UploadArea>
          )}
        </LeftPanel>

        <RightPanel>
          <AnalysisResultsPanel
            analysisData={analysisData}
            onGenerateCorrected={handleGenerateCorrected}
            onDownloadCorrected={handleDownloadCorrected}
            correctedPdfAvailable={correctedPdfAvailable}
          />
        </RightPanel>
      </Content>
    </Container>
  )
}

export default PDFAnalysis
