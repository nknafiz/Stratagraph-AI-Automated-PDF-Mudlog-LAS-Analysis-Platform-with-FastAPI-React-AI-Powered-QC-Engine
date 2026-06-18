from typing import Dict, Any, List, Optional, Tuple
import fitz  # PyMuPDF
from dataclasses import dataclass
from enum import Enum


class AnnotationColor(Enum):
    """Colors for different error types."""
    GRAMMAR = (1.0, 0.0, 0.0)  # Red
    SPELLING = (1.0, 0.5, 0.0)  # Orange
    FORMATTING = (0.0, 0.5, 1.0)  # Blue
    MATHEMATICAL = (0.8, 0.0, 0.8)  # Purple
    TECHNICAL = (0.0, 0.8, 0.0)  # Green
    CRITICAL = (1.0, 0.0, 0.0)  # Red
    MAJOR = (1.0, 0.5, 0.0)  # Orange
    MINOR = (0.5, 0.5, 0.5)  # Gray


@dataclass
class ErrorAnnotation:
    """Represents an error annotation with location and details."""
    page_number: int
    x0: float
    y0: float
    x1: float
    y1: float
    error_type: str
    severity: str
    message: str
    suggestion: Optional[str] = None
    original_text: Optional[str] = None


class PDFAnnotator:
    """
    Annotate PDFs with error markers, highlights, and comments.
    Uses PyMuPDF to add visual annotations to PDF pages.
    """
    
    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path
        self.doc = fitz.open(pdf_path)
        self.annotations: List[ErrorAnnotation] = []
    
    def add_annotation(self, annotation: ErrorAnnotation):
        """Add an annotation to the list."""
        self.annotations.append(annotation)
    
    def add_annotations_from_checks(self, check_results: List[Dict[str, Any]]):
        """
        Add annotations from QC check results.
        Extracts error information from check metadata.
        """
        for check in check_results:
            metadata = check.get("metadata", {})
            
            # Extract errors from metadata
            errors = []
            if isinstance(metadata, dict):
                if "errors" in metadata:
                    errors.extend(metadata["errors"])
                if "issues" in metadata:
                    errors.extend(metadata["issues"])
            
            # Convert errors to annotations
            for error in errors:
                annotation = self._error_to_annotation(error, check)
                if annotation:
                    self.annotations.append(annotation)
    
    def _error_to_annotation(self, error: Dict[str, Any], check: Dict[str, Any]) -> Optional[ErrorAnnotation]:
        """Convert an error dictionary to an ErrorAnnotation object."""
        try:
            # Extract coordinates if available
            page_number = error.get("page_number", 1)
            x0 = error.get("x0", error.get("left", 0))
            y0 = error.get("y0", error.get("top", 0))
            x1 = error.get("x1", error.get("right", 0))
            y1 = error.get("y1", error.get("bottom", 0))
            
            # If no coordinates, use default values (will need to search for text)
            if x0 == 0 and y0 == 0 and x1 == 0 and y1 == 0:
                # Try to find text coordinates
                search_text = error.get("original", error.get("text", error.get("expression", "")))
                if search_text:
                    coords = self.find_text_coordinates(search_text, page_number)
                    if coords:
                        x0, y0, x1, y1 = coords[0]
                    else:
                        # Default to page center if text not found
                        page = self.doc[page_number - 1]
                        rect = page.rect
                        x0, y0, x1, y1 = rect.x0 + 50, rect.y0 + 50, rect.x1 - 50, rect.y0 + 100
            
            # Determine error type and severity
            error_type = error.get("error_type", error.get("issue_type", "general"))
            severity = error.get("severity", check.get("severity", "minor"))
            
            # Create annotation
            return ErrorAnnotation(
                page_number=page_number,
                x0=x0,
                y0=y0,
                x1=x1,
                y1=y1,
                error_type=error_type,
                severity=severity,
                message=error.get("suggestion", error.get("description", "")),
                suggestion=error.get("suggestion"),
                original_text=error.get("original", error.get("text", error.get("expression", "")))
            )
        except Exception as e:
            print(f"Error converting error to annotation: {e}")
            return None
    
    def find_text_coordinates(self, search_text: str, page_number: int) -> Optional[Tuple[float, float, float, float]]:
        """Find coordinates for a given text on a specific page."""
        try:
            if page_number < 1 or page_number > len(self.doc):
                return None
            
            page = self.doc[page_number - 1]
            text_instances = page.search_for(search_text)
            
            if text_instances:
                inst = text_instances[0]
                return (inst.x0, inst.y0, inst.x1, inst.y1)
        except Exception as e:
            print(f"Error finding text coordinates: {e}")
        
        return None
    
    def generate_annotated_pdf(self, output_path: str) -> str:
        """
        Generate an annotated PDF with all error markers.
        Returns the path to the annotated PDF.
        """
        # Group annotations by page
        annotations_by_page = {}
        for annotation in self.annotations:
            if annotation.page_number not in annotations_by_page:
                annotations_by_page[annotation.page_number] = []
            annotations_by_page[annotation.page_number].append(annotation)
        
        # Apply annotations to each page
        for page_num, page_annotations in annotations_by_page.items():
            if page_num < 1 or page_num > len(self.doc):
                continue
            
            page = self.doc[page_num - 1]
            
            for annotation in page_annotations:
                self._apply_annotation(page, annotation)
        
        # Save the annotated PDF
        self.doc.save(output_path)
        self.doc.close()
        
        return output_path
    
    def _apply_annotation(self, page, annotation: ErrorAnnotation):
        """Apply a single annotation to a page."""
        try:
            # Create rectangle for the annotation
            rect = fitz.Rect(annotation.x0, annotation.y0, annotation.x1, annotation.y1)
            
            # Get color based on error type and severity
            color = self._get_annotation_color(annotation.error_type, annotation.severity)
            
            # Add highlight (red/yellow highlight)
            page.add_highlight_annot(rect, color=color)
            
            # Add red box around the error for visibility
            page.draw_rect(
                rect,
                color=(1, 0, 0),  # Red border
                width=1.5
            )
            
            # Add comment/tooltip with error details
            comment_text = f"{annotation.error_type.upper()}: {annotation.message}"
            if annotation.suggestion:
                comment_text += f"\nSuggestion: {annotation.suggestion}"
            if annotation.original_text:
                comment_text += f"\nOriginal: {annotation.original_text}"
            
            # Add text comment near the annotation
            point = fitz.Point(annotation.x1 + 5, annotation.y0)
            page.insert_text(
                point,
                f"[{annotation.severity.upper()}] {annotation.error_type}",
                fontsize=8,
                color=(1, 0, 0)
            )
            
            # Add popup annotation with full details
            popup_rect = fitz.Rect(annotation.x1 + 10, annotation.y0, annotation.x1 + 210, annotation.y0 + 60)
            annot = page.add_text_annot(popup_rect, comment_text)
            annot.set_info("Title", f"{annotation.error_type} - {annotation.severity}")
            annot.set_colors(stroke=color)
            
        except Exception as e:
            print(f"Error applying annotation: {e}")
    
    def _get_annotation_color(self, error_type: str, severity: str) -> Tuple[float, float, float]:
        """Get color for annotation based on error type and severity."""
        # First check severity
        if severity.lower() == "critical":
            return AnnotationColor.CRITICAL.value
        elif severity.lower() == "major":
            return AnnotationColor.MAJOR.value
        elif severity.lower() == "minor":
            return AnnotationColor.MINOR.value
        
        # Then check error type
        error_type_lower = error_type.lower()
        if "grammar" in error_type_lower:
            return AnnotationColor.GRAMMAR.value
        elif "spelling" in error_type_lower:
            return AnnotationColor.SPELLING.value
        elif "formatting" in error_type_lower:
            return AnnotationColor.FORMATTING.value
        elif "math" in error_type_lower:
            return AnnotationColor.MATHEMATICAL.value
        elif "technical" in error_type_lower:
            return AnnotationColor.TECHNICAL.value
        
        return AnnotationColor.CRITICAL.value  # Default to red
    
    def generate_summary_page(self) -> fitz.Page:
        """Generate a summary page with error statistics."""
        # Create a new page at the beginning
        summary_page = self.doc.new_page(width=612, height=792)  # Letter size
        
        # Count errors by type and severity
        error_counts = {}
        severity_counts = {"critical": 0, "major": 0, "minor": 0}
        
        for annotation in self.annotations:
            error_type = annotation.error_type
            severity = annotation.severity.lower()
            
            if error_type not in error_counts:
                error_counts[error_type] = 0
            error_counts[error_type] += 1
            
            if severity in severity_counts:
                severity_counts[severity] += 1
        
        # Add summary text
        y_position = 50
        line_height = 20
        
        # Title
        summary_page.insert_text(
            fitz.Point(50, y_position),
            "PDF QUALITY ANALYSIS REPORT",
            fontsize=18,
            fontname="helvetica-bold"
        )
        y_position += 30
        
        # Total errors
        summary_page.insert_text(
            fitz.Point(50, y_position),
            f"Total Errors Found: {len(self.annotations)}",
            fontsize=14,
            fontname="helvetica-bold"
        )
        y_position += line_height
        
        # Errors by type
        summary_page.insert_text(
            fitz.Point(50, y_position),
            "Errors by Type:",
            fontsize=12,
            fontname="helvetica-bold"
        )
        y_position += line_height
        
        for error_type, count in error_counts.items():
            summary_page.insert_text(
                fitz.Point(70, y_position),
                f"  - {error_type}: {count}",
                fontsize=10
            )
            y_position += line_height
        
        y_position += 10
        
        # Errors by severity
        summary_page.insert_text(
            fitz.Point(50, y_position),
            "Errors by Severity:",
            fontsize=12,
            fontname="helvetica-bold"
        )
        y_position += line_height
        
        for severity, count in severity_counts.items():
            color = self._get_annotation_color("", severity)
            summary_page.insert_text(
                fitz.Point(70, y_position),
                f"  - {severity.upper()}: {count}",
                fontsize=10,
                color=color
            )
            y_position += line_height
        
        return summary_page
    
    def close(self):
        """Close the PDF document."""
        if self.doc:
            self.doc.close()


async def annotate_pdf_with_errors(
    pdf_path: str,
    output_path: str,
    check_results: List[Dict[str, Any]]
) -> str:
    """
    Main entry point for PDF annotation.
    
    Args:
        pdf_path: Path to the original PDF
        output_path: Path where the annotated PDF should be saved
        check_results: List of QC check results containing error information
    
    Returns:
        Path to the annotated PDF
    """
    annotator = PDFAnnotator(pdf_path)
    
    try:
        # Add annotations from check results
        annotator.add_annotations_from_checks(check_results)
        
        # Generate summary page
        annotator.generate_summary_page()
        
        # Generate annotated PDF
        result_path = annotator.generate_annotated_pdf(output_path)
        
        return result_path
    finally:
        annotator.close()
