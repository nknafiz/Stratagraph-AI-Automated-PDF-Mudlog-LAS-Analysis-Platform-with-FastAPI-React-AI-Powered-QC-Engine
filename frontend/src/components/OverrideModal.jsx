import styled from 'styled-components'
import { theme } from '../styles/theme'

const Overlay = styled.div`
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
`

const Modal = styled.div`
  background: white;
  padding: ${theme.spacing.xl};
  border-radius: ${theme.borderRadius.lg};
  box-shadow: ${theme.shadows.lg};
  max-width: 500px;
  width: 90%;
`

const Title = styled.h2`
  font-size: 1.25rem;
  color: ${theme.colors.text};
  margin-bottom: ${theme.spacing.lg};
`

const TextArea = styled.textarea`
  width: 100%;
  padding: ${theme.spacing.md};
  border: 1px solid ${theme.colors.border};
  border-radius: ${theme.borderRadius.md};
  font-size: 1rem;
  min-height: 120px;
  resize: vertical;
  
  &:focus {
    outline: none;
    border-color: ${theme.colors.primary};
  }
`

const ButtonGroup = styled.div`
  display: flex;
  gap: ${theme.spacing.md};
  margin-top: ${theme.spacing.lg};
  justify-content: flex-end;
`

const Button = styled.button`
  padding: ${theme.spacing.md} ${theme.spacing.lg};
  border: none;
  border-radius: ${theme.borderRadius.md};
  font-size: 0.875rem;
  font-weight: 600;
  cursor: pointer;
  
  ${props => props.primary && `
    background: ${theme.colors.primary};
    color: white;
    
    &:hover {
      background: #1d4ed8;
    }
  `}
  
  ${props => props.secondary && `
    background: ${theme.colors.surface};
    color: ${theme.colors.text};
    border: 1px solid ${theme.colors.border};
    
    &:hover {
      background: ${theme.colors.border};
    }
  `}
`

function OverrideModal({ isOpen, onClose, onConfirm, checkName }) {
  const [comment, setComment] = useState('')

  if (!isOpen) return null

  const handleConfirm = () => {
    if (comment.trim()) {
      onConfirm(comment)
      setComment('')
    }
  }

  return (
    <Overlay>
      <Modal>
        <Title>Override Check: {checkName}</Title>
        <TextArea
          placeholder="Enter override comment (required)"
          value={comment}
          onChange={(e) => setComment(e.target.value)}
        />
        <ButtonGroup>
          <Button secondary onClick={onClose}>Cancel</Button>
          <Button primary onClick={handleConfirm} disabled={!comment.trim()}>
            Confirm Override
          </Button>
        </ButtonGroup>
      </Modal>
    </Overlay>
  )
}

export default OverrideModal
