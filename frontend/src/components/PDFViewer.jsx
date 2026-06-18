import { useState } from 'react'
import styled from 'styled-components'
import { Document, Page, pdfjs } from 'react-pdf'
import { theme } from '../styles/theme'

// Set up PDF.js worker
pdfjs.GlobalWorkerOptions.workerSrc = `//cdnjs.cloudflare.com/ajax/libs/pdf.js/${pdfjs.version}/pdf.worker.min.js`

const ViewerContainer = styled.div`
  width: 100%;
  height: 100%;
  overflow: auto;
  background: ${theme.colors.surface};
  border-radius: ${theme.borderRadius.lg};
`

const DocumentWrapper = styled.div`
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: ${theme.spacing.lg};
`

const PageWrapper = styled.div`
  position: relative;
  margin-bottom: ${theme.spacing.lg};
  box-shadow: ${theme.shadows.md};
`

const HighlightOverlay = styled.div`
  position: absolute;
  background: rgba(255, 0, 0, 0.3);
  border: 2px solid red;
  pointer-events: none;
  z-index: 10;
`

const ErrorBadge = styled.div`
  position: absolute;
  background: ${theme.colors.danger};
  color: white;
  padding: ${theme.spacing.xs} ${theme.spacing.sm};
  border-radius: ${theme.borderRadius.sm};
  font-size: 0.75rem;
  font-weight: 600;
  z-index: 11;
  cursor: pointer;
  pointer-events: auto;
  white-space: nowrap;
`

const Tooltip = styled.div`
  position: absolute;
  background: ${theme.colors.text};
  color: white;
  padding: ${theme.spacing.sm};
  border-radius: ${theme.borderRadius.md};
  font-size: 0.875rem;
  max-width: 300px;
  z-index: 12;
  box-shadow: ${theme.shadows.lg};
  pointer-events: none;
  opacity: ${props => props.visible ? 1 : 0};
  transition: opacity 0.2s;
`

const LoadingText = styled.div`
  text-align: center;
  padding: ${theme.spacing.xl};
  color: ${theme.colors.textSecondary};
`

function PDFViewer({ pdfFile, errors = [], onPageLoad }) {
  const [numPages, setNumPages] = useState(null)
  const [currentPage, setCurrentPage] = useState(1)
  const [hoveredError, setHoveredError] = useState(null)

  const onDocumentLoadSuccess = ({ numPages }) => {
    setNumPages(numPages)
  }

  const onPageLoadSuccess = (page) => {
    if (onPageLoad) {
      onPageLoad(page)
    }
  }

  // Group errors by page
  const errorsByPage = errors.reduce((acc, error) => {
    const pageNum = error.page_number || 1
    if (!acc[pageNum]) {
      acc[pageNum] = []
    }
    acc[pageNum].push(error)
    return acc
  }, {})

  // Generate highlight positions (simplified - in production would use actual coordinates)
  const generateHighlightPositions = (pageErrors, pageIndex) => {
    // This is a simplified version - in production, you would:
    // 1. Use PDF.js text layer to find exact coordinates
    // 2. Match error text to text layer positions
    // 3. Return precise highlight rectangles
    
    const positions = []
    const baseY = 100 + (pageIndex * 50) // Simplified positioning
    
    pageErrors.forEach((error, index) => {
      positions.push({
        x: 50 + (index % 3) * 200,
        y: baseY + Math.floor(index / 3) * 30,
        width: 150,
        height: 25,
        error: error
      })
    })
    
    return positions
  }

  return (
    <ViewerContainer>
      {pdfFile ? (
        <DocumentWrapper>
          <Document
            file={pdfFile}
            onLoadSuccess={onDocumentLoadSuccess}
          >
            {numPages && Array.from(new Array(numPages), (el, index) => (
              <PageWrapper key={`page_${index + 1}`}>
                <Page
                  pageNumber={index + 1}
                  onLoadSuccess={onPageLoadSuccess}
                  width={600}
                />
                {errorsByPage[index + 1] && (
                  <>
                    {generateHighlightPositions(errorsByPage[index + 1], index).map((pos, i) => (
                      <div key={i}>
                        <HighlightOverlay
                          style={{
                            left: `${pos.x}px`,
                            top: `${pos.y}px`,
                            width: `${pos.width}px`,
                            height: `${pos.height}px`
                          }}
                        />
                        <ErrorBadge
                          style={{
                            left: `${pos.x + pos.width + 5}px`,
                            top: `${pos.y}px`
                          }}
                          onMouseEnter={() => setHoveredError(pos.error)}
                          onMouseLeave={() => setHoveredError(null)}
                        >
                          {pos.error.error_type || 'Error'}
                        </ErrorBadge>
                        {hoveredError === pos.error && (
                          <Tooltip
                            visible
                            style={{
                              left: `${pos.x + pos.width + 5}px`,
                              top: `${pos.y + 30}px`
                            }}
                          >
                            <strong>{pos.error.error_type || 'Error'}</strong>
                            <br />
                            {pos.error.original || pos.error.description || 'Issue detected'}
                            {pos.error.suggestion && (
                              <>
                                <br />
                                <em>Suggestion: {pos.error.suggestion}</em>
                              </>
                            )}
                          </Tooltip>
                        )}
                      </div>
                    ))}
                  </>
                )}
              </PageWrapper>
            ))}
          </Document>
        </DocumentWrapper>
      ) : (
        <LoadingText>No PDF file loaded</LoadingText>
      )}
    </ViewerContainer>
  )
}

export default PDFViewer
