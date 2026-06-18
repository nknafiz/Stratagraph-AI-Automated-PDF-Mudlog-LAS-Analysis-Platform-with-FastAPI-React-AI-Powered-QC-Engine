import styled from 'styled-components'
import { theme } from '../styles/theme'
import { Upload } from 'lucide-react'

const Dropzone = styled.div`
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

const Icon = styled.div`
  width: 48px;
  height: 48px;
  margin: 0 auto ${theme.spacing.md};
  color: ${theme.colors.textSecondary};
`

const Text = styled.p`
  color: ${theme.colors.text};
  margin-bottom: ${theme.spacing.sm};
`

const Subtext = styled.p`
  font-size: 0.875rem;
  color: ${theme.colors.textSecondary};
`

function FileDropzone({ onDrop, onDragOver, onDragLeave, dragOver, children }) {
  return (
    <Dropzone
      onDragOver={onDragOver}
      onDragLeave={onDragLeave}
      onDrop={onDrop}
      dragOver={dragOver}
    >
      <Icon>
        <Upload size={48} />
      </Icon>
      <Text>Drag and drop files here, or click to select</Text>
      <Subtext>Supported: Daily Reports (PDF), Mudlogs (PDF), LAS files</Subtext>
      {children}
    </Dropzone>
  )
}

export default FileDropzone
