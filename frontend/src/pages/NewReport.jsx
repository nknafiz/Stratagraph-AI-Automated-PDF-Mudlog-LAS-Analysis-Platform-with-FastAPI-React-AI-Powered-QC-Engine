import { useState } from 'react'
import styled from 'styled-components'
import { useNavigate } from 'react-router-dom'
import { theme } from '../styles/theme'
import { Upload, Play, ArrowLeft, Check, X } from 'lucide-react'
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

const Section = styled.div`
  margin-bottom: ${theme.spacing.xl};
`

const SectionTitle = styled.h2`
  font-size: 1.125rem;
  color: ${theme.colors.text};
  margin-bottom: ${theme.spacing.md};
`

const Input = styled.input`
  width: 100%;
  padding: ${theme.spacing.md};
  border: 1px solid ${theme.colors.border};
  border-radius: ${theme.borderRadius.md};
  font-size: 1rem;
  
  &:focus {
    outline: none;
    border-color: ${theme.colors.primary};
  }
`

const FileDropzone = styled.div`
  border: 2px dashed ${theme.colors.border};
  border-radius: ${theme.borderRadius.lg};
  padding: ${theme.spacing['2xl']};
  text-align: center;
  cursor: pointer;
  transition: border-color 0.2s, background 0.2s;
  
  &:hover {
    border-color: ${theme.colors.primary};
    background: ${theme.colors.primary}5;
  }
  
  ${props => props.dragOver && `
    border-color: ${theme.colors.primary};
    background: ${theme.colors.primary}10;
  `}
`

const FileIcon = styled.div`
  width: 48px;
  height: 48px;
  margin: 0 auto ${theme.spacing.md};
  color: ${theme.colors.textSecondary};
`

const FileList = styled.div`
  display: flex;
  flex-direction: column;
  gap: ${theme.spacing.sm};
  margin-top: ${theme.spacing.lg};
`

const FileItem = styled.div`
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: ${theme.spacing.md};
  background: ${theme.colors.surface};
  border-radius: ${theme.borderRadius.md};
  border: 1px solid ${theme.colors.border};
`

const FileInfo = styled.div`
  display: flex;
  align-items: center;
  gap: ${theme.spacing.md};
`

const FileType = styled.span`
  padding: ${theme.spacing.xs} ${theme.spacing.sm};
  background: ${theme.colors.primary}10;
  color: ${theme.colors.primary};
  border-radius: ${theme.borderRadius.sm};
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
`

const RemoveButton = styled.button`
  background: none;
  border: none;
  color: ${theme.colors.danger};
  cursor: pointer;
  padding: ${theme.spacing.xs};
  
  &:hover {
    background: ${theme.colors.danger}10;
    border-radius: ${theme.borderRadius.sm};
  }
`

const Button = styled.button`
  display: flex;
  align-items: center;
  justify-content: center;
  gap: ${theme.spacing.sm};
  padding: ${theme.spacing.md} ${theme.spacing.xl};
  background: ${theme.colors.primary};
  color: white;
  border: none;
  border-radius: ${theme.borderRadius.md};
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;
  
  &:hover {
    background: #1d4ed8;
  }
  
  &:disabled {
    background: ${theme.colors.secondary};
    cursor: not-allowed;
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

const StatusMessage = styled.div`
  padding: ${theme.spacing.md};
  border-radius: ${theme.borderRadius.md};
  margin-top: ${theme.spacing.lg};
  
  ${props => props.success && `
    background: ${theme.colors.success}10;
    color: ${theme.colors.success};
    border: 1px solid ${theme.colors.success}30;
  `}
  
  ${props => props.error && `
    background: ${theme.colors.danger}10;
    color: ${theme.colors.danger};
    border: 1px solid ${theme.colors.danger}30;
  `}
`

function NewReport() {
  const navigate = useNavigate()
  const [jobName, setJobName] = useState('')
  const [files, setFiles] = useState([])
  const [dragOver, setDragOver] = useState(false)
  const [loading, setLoading] = useState(false)
  const [reportId, setReportId] = useState(null)
  const [status, setStatus] = useState(null)
  const [error, setError] = useState('')

  const handleDrop = (e) => {
    e.preventDefault()
    setDragOver(false)
    
    const newFiles = Array.from(e.dataTransfer.files).map(file => ({
      file,
      type: getFileType(file.name),
      id: Math.random().toString(36).substr(2, 9)
    }))
    
    setFiles([...files, ...newFiles])
  }

  const handleFileSelect = (e) => {
    const newFiles = Array.from(e.target.files).map(file => ({
      file,
      type: getFileType(file.name),
      id: Math.random().toString(36).substr(2, 9)
    }))
    
    setFiles([...files, ...newFiles])
  }

  const getFileType = (filename) => {
    const lower = filename.toLowerCase()
    if (lower.includes('daily') || lower.includes('report')) return 'daily_report'
    if (lower.includes('mudlog') || lower.includes('1in')) return 'mudlog_1in'
    if (lower.includes('5in')) return 'mudlog_5in'
    if (lower.endsWith('.las')) return 'las'
    if (lower.endsWith('.pdf')) return 'general_pdf'
    return 'general_pdf'  // Default to general PDF for any other file
  }

  const removeFile = (id) => {
    setFiles(files.filter(f => f.id !== id))
  }

  const createReport = async () => {
    if (!jobName.trim()) {
      setError('Please enter a job name')
      return
    }

    setLoading(true)
    setError('')

    try {
      const report = await reportsAPI.create(jobName)
      setReportId(report.id)
      setStatus({ success: true, message: 'Report created successfully' })
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to create report')
    } finally {
      setLoading(false)
    }
  }

  const uploadFiles = async () => {
    if (!reportId) return

    setLoading(true)
    setError('')

    try {
      for (const fileData of files) {
        await reportsAPI.uploadFile(reportId, fileData.file, fileData.type)
      }
      setStatus({ success: true, message: 'All files uploaded successfully' })
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to upload files')
    } finally {
      setLoading(false)
    }
  }

  const runQC = async () => {
    if (!reportId) return

    setLoading(true)
    setError('')

    try {
      await reportsAPI.runQC(reportId)
      setStatus({ success: true, message: 'QC engine started' })
      setTimeout(() => navigate(`/reports/${reportId}`), 2000)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to start QC')
    } finally {
      setLoading(false)
    }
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
        <Card>
          <Title>Create New QC Report</Title>

          <Section>
            <SectionTitle>Job Name</SectionTitle>
            <Input
              placeholder="Enter job name (e.g., Well-12345-QC)"
              value={jobName}
              onChange={(e) => setJobName(e.target.value)}
            />
          </Section>

          <Section>
            <SectionTitle>Upload Files</SectionTitle>
            <FileDropzone
              dragOver={dragOver}
              onDragOver={(e) => { e.preventDefault(); setDragOver(true) }}
              onDragLeave={() => setDragOver(false)}
              onDrop={handleDrop}
            >
              <FileIcon>
                <Upload size={48} />
              </FileIcon>
              <p>Drag and drop files here, or click to select</p>
              <p style={{ fontSize: '0.875rem', color: theme.colors.textSecondary, marginTop: theme.spacing.sm }}>
                Supported: Daily Reports (PDF), Mudlogs (PDF), LAS files, General PDFs (any PDF document)
              </p>
              <input
                type="file"
                multiple
                onChange={handleFileSelect}
                style={{ display: 'none' }}
                id="file-input"
              />
              <label htmlFor="file-input" style={{ cursor: 'pointer', color: theme.colors.primary }}>
                Browse files
              </label>
            </FileDropzone>

            {files.length > 0 && (
              <FileList>
                {files.map(file => (
                  <FileItem key={file.id}>
                    <FileInfo>
                      <FileType>{file.type}</FileType>
                      <span>{file.file.name}</span>
                    </FileInfo>
                    <RemoveButton onClick={() => removeFile(file.id)}>
                      <X size={16} />
                    </RemoveButton>
                  </FileItem>
                ))}
              </FileList>
            )}
          </Section>

          {error && <StatusMessage error>{error}</StatusMessage>}
          {status && <StatusMessage success>{status.message}</StatusMessage>}

          <div style={{ display: 'flex', gap: theme.spacing.md, marginTop: theme.spacing.xl }}>
            {!reportId ? (
              <Button onClick={createReport} disabled={loading || !jobName.trim()}>
                {loading ? 'Creating...' : 'Create Report'}
              </Button>
            ) : files.length > 0 ? (
              <Button onClick={uploadFiles} disabled={loading}>
                {loading ? 'Uploading...' : 'Upload Files'}
              </Button>
            ) : (
              <Button onClick={runQC} disabled={loading}>
                {loading ? 'Starting...' : <><Play size={16} /> Run QC</>}
              </Button>
            )}
          </div>
        </Card>
      </Content>
    </Container>
  )
}

export default NewReport
