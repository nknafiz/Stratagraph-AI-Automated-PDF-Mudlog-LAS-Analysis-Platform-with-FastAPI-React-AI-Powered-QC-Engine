"""
Logging configuration for QC engine.
Provides structured logging with context for debugging and monitoring.
"""
import logging
import sys
from typing import Optional
from datetime import datetime


class QCLogger:
    """Custom logger for QC engine with structured logging."""
    
    def __init__(self, name: str = "qc_engine", level: int = logging.INFO):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(level)
        
        # Prevent duplicate handlers
        if not self.logger.handlers:
            # Console handler
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(level)
            
            # Formatter with timestamp, level, and context
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            console_handler.setFormatter(formatter)
            
            self.logger.addHandler(console_handler)
    
    def info(self, message: str, context: Optional[dict] = None):
        """Log info message with optional context."""
        if context:
            message = f"{message} | Context: {context}"
        self.logger.info(message)
    
    def warning(self, message: str, context: Optional[dict] = None):
        """Log warning message with optional context."""
        if context:
            message = f"{message} | Context: {context}"
        self.logger.warning(message)
    
    def error(self, message: str, context: Optional[dict] = None, exc_info: bool = False):
        """Log error message with optional context and exception info."""
        if context:
            message = f"{message} | Context: {context}"
        self.logger.error(message, exc_info=exc_info)
    
    def debug(self, message: str, context: Optional[dict] = None):
        """Log debug message with optional context."""
        if context:
            message = f"{message} | Context: {context}"
        self.logger.debug(message)
    
    def log_check_start(self, check_name: str, category: str):
        """Log the start of a QC check."""
        self.info(f"Starting QC check: {check_name}", {
            "check_name": check_name,
            "category": category,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    def log_check_complete(self, check_name: str, result: str, score: float, errors_count: int):
        """Log the completion of a QC check."""
        self.info(f"Completed QC check: {check_name}", {
            "check_name": check_name,
            "result": result,
            "score": score,
            "errors_count": errors_count,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    def log_check_error(self, check_name: str, error: str):
        """Log an error during a QC check."""
        self.error(f"Error in QC check: {check_name}", {
            "check_name": check_name,
            "error": error,
            "timestamp": datetime.utcnow().isoformat()
        }, exc_info=True)
    
    def log_pdf_extraction_start(self, file_path: str, file_type: str):
        """Log the start of PDF extraction."""
        self.info(f"Starting PDF extraction", {
            "file_path": file_path,
            "file_type": file_type,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    def log_pdf_extraction_complete(self, file_path: str, page_count: int, text_length: int):
        """Log the completion of PDF extraction."""
        self.info(f"Completed PDF extraction", {
            "file_path": file_path,
            "page_count": page_count,
            "text_length": text_length,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    def log_annotation_start(self, pdf_path: str, error_count: int):
        """Log the start of PDF annotation."""
        self.info(f"Starting PDF annotation", {
            "pdf_path": pdf_path,
            "error_count": error_count,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    def log_annotation_complete(self, output_path: str, annotations_added: int):
        """Log the completion of PDF annotation."""
        self.info(f"Completed PDF annotation", {
            "output_path": output_path,
            "annotations_added": annotations_added,
            "timestamp": datetime.utcnow().isoformat()
        })


# Global logger instance
qc_logger = QCLogger()
