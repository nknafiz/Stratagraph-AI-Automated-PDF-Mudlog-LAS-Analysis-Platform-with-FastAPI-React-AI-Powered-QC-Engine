from typing import Dict, Any, Optional, List, Tuple
import pdfplumber
import fitz  # PyMuPDF
from datetime import datetime
import re


class PDFExtractor:
    """
    Extract structured data from PDF files (Daily Reports, Mudlogs).
    Uses pdfplumber for table extraction and PyMuPDF for text/layout analysis.
    """
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.pdfplumber_pdf = None
        self.pymupdf_pdf = None
    
    async def __aenter__(self):
        self.pdfplumber_pdf = pdfplumber.open(self.file_path)
        self.pymupdf_pdf = fitz.open(self.file_path)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.pdfplumber_pdf:
            self.pdfplumber_pdf.close()
        if self.pymupdf_pdf:
            self.pymupdf_pdf.close()
    
    def extract_daily_report(self) -> Dict[str, Any]:
        """Extract data from Daily Report PDF."""
        data = {
            "uwi": None,
            "well_name": None,
            "operator": None,
            "report_date": None,
            "start_depth": None,
            "end_depth": None,
            "drilling_parameters": [],
            "gas_components": {},
            "sections": [],
            "headers_footers": [],
            "text": ""  # Full text content for mathematical validation
        }
        
        # Extract full text from all pages
        full_text = []
        for page in self.pdfplumber_pdf.pages:
            page_text = page.extract_text()
            if page_text:
                full_text.append(page_text)
        
        data["text"] = " ".join(full_text)
        
        # Extract from first page for header information
        if len(self.pdfplumber_pdf.pages) > 0:
            first_page = self.pdfplumber_pdf.pages[0]
            text = first_page.extract_text()
            
            # Try to extract well info using regex patterns
            data.update(self._extract_well_info(text))
            data["report_date"] = self._extract_date(text)
            
            # Extract depth range
            depth_range = self._extract_depth_range(text)
            if depth_range:
                data["start_depth"] = depth_range[0]
                data["end_depth"] = depth_range[1]
        
        # Extract drilling parameters from tables
        data["drilling_parameters"] = self._extract_drilling_params()
        
        # Extract gas components
        data["gas_components"] = self._extract_gas_components()
        
        # Extract sections
        data["sections"] = self._extract_sections()
        
        # Extract headers/footers
        data["headers_footers"] = self._extract_headers_footers()
        
        return data
    
    def extract_mudlog(self) -> Dict[str, Any]:
        """Extract data from Mudlog PDF (1-inch or 5-inch)."""
        data = {
            "uwi": None,
            "well_name": None,
            "operator": None,
            "header_date": None,
            "start_depth": None,
            "end_depth": None,
            "sections": [],
            "headers_footers": [],
            "text": ""  # Full text content for mathematical validation
        }
        
        # Extract full text from all pages
        full_text = []
        for page in self.pdfplumber_pdf.pages:
            page_text = page.extract_text()
            if page_text:
                full_text.append(page_text)
        
        data["text"] = " ".join(full_text)
        
        # Extract from first page
        if len(self.pdfplumber_pdf.pages) > 0:
            first_page = self.pdfplumber_pdf.pages[0]
            text = first_page.extract_text()
            
            data.update(self._extract_well_info(text))
            data["header_date"] = self._extract_date(text)
            
            depth_range = self._extract_depth_range(text)
            if depth_range:
                data["start_depth"] = depth_range[0]
                data["end_depth"] = depth_range[1]
        
        # Extract sections
        data["sections"] = self._extract_sections()
        
        # Extract headers/footers
        data["headers_footers"] = self._extract_headers_footers()
        
        return data
    
    def _extract_well_info(self, text: str) -> Dict[str, str]:
        """Extract UWI, well name, operator from text."""
        result = {"uwi": None, "well_name": None, "operator": None}
        
        # Common patterns for well information
        uwi_patterns = [
            r"UWI[:\s]*([A-Za-z0-9\-]+)",
            r"API[:\s]*([A-Za-z0-9\-]+)",
            r"Well\s*ID[:\s]*([A-Za-z0-9\-]+)"
        ]
        
        well_name_patterns = [
            r"Well\s*Name[:\s]*([^\n]+)",
            r"Location[:\s]*([^\n]+)"
        ]
        
        operator_patterns = [
            r"Operator[:\s]*([^\n]+)",
            r"Company[:\s]*([^\n]+)"
        ]
        
        for pattern in uwi_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                result["uwi"] = match.group(1).strip()
                break
        
        for pattern in well_name_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                result["well_name"] = match.group(1).strip()
                break
        
        for pattern in operator_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                result["operator"] = match.group(1).strip()
                break
        
        return result
    
    def _extract_date(self, text: str) -> Optional[str]:
        """Extract date from text."""
        date_patterns = [
            r"Date[:\s]*(\d{4}[-/]\d{2}[-/]\d{2})",
            r"Date[:\s]*(\d{2}[-/]\d{2}[-/]\d{4})",
            r"(\d{4}[-/]\d{2}[-/]\d{2})"
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return None
    
    def _extract_depth_range(self, text: str) -> Optional[tuple]:
        """Extract depth range from text."""
        pattern = r"Depth[:\s]*(\d+(?:\.\d+)?)\s*[-–to]+\s*(\d+(?:\.\d+)?)"
        match = re.search(pattern, text, re.IGNORECASE)
        
        if match:
            return (float(match.group(1)), float(match.group(2)))
        
        return None
    
    def _extract_drilling_params(self) -> List[Dict[str, Any]]:
        """Extract drilling parameters from tables."""
        params = []
        
        for page in self.pdfplumber_pdf.pages:
            tables = page.extract_tables()
            
            for table in tables:
                if not table:
                    continue
                
                # Look for drilling parameter table
                # This is a simplified implementation - real implementation would need
                # more sophisticated table detection
                for row in table:
                    if row and len(row) >= 4:
                        try:
                            params.append({
                                "time": str(row[0]) if row[0] else None,
                                "wob": float(row[1]) if row[1] else 0,
                                "rpm": float(row[2]) if row[2] else 0,
                                "flow": float(row[3]) if row[3] else 0,
                                "is_drilling": True  # Simplified
                            })
                        except (ValueError, TypeError):
                            continue
        
        return params
    
    def _extract_gas_components(self) -> Dict[str, float]:
        """Extract gas components from text/tables."""
        components = {}
        
        for page in self.pdfplumber_pdf.pages:
            text = page.extract_text()
            
            # Look for gas component values
            gas_pattern = r"(C1|C2|C3|iC4|nC4|iC5|nC5|Total\s*Gas)[:\s]*(\d+(?:\.\d+)?)"
            matches = re.finditer(gas_pattern, text, re.IGNORECASE)
            
            for match in matches:
                component = match.group(1).replace(" ", "")
                value = float(match.group(2))
                components[component] = value
        
        return components
    
    def _extract_sections(self) -> List[str]:
        """Extract section names from document."""
        sections = set()
        
        for page in self.pdfplumber_pdf.pages:
            text = page.extract_text()
            
            # Common section headers
            section_patterns = [
                r"Well\s*Information",
                r"Drilling\s*Parameters",
                r"Gas\s*Analysis",
                r"Lithology",
                r"Show\s*Description",
                r"Recommendations"
            ]
            
            for pattern in section_patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    sections.add(pattern.replace(r"\s", " "))
        
        return list(sections)
    
    def _extract_headers_footers(self) -> List[Dict[str, Any]]:
        """Extract header and footer information from each page."""
        headers_footers = []
        
        for i, page in enumerate(self.pdfplumber_pdf.pages):
            # Get text from top and bottom of page
            text = page.extract_text()
            lines = text.split("\n")
            
            header = {}
            footer = {}
            
            if lines:
                # First few lines as header
                for line in lines[:3]:
                    if "well" in line.lower():
                        header["well_name"] = line.strip()
                    elif "date" in line.lower():
                        header["date"] = line.strip()
                    elif "company" in line.lower() or "operator" in line.lower():
                        header["company"] = line.strip()
                
                # Last few lines as footer
                for line in lines[-3:]:
                    if "page" in line.lower():
                        footer["page_number"] = line.strip()
            
            headers_footers.append({
                "page": i + 1,
                "header": header,
                "footer": footer
            })
        
        return headers_footers
    
    def extract_general_pdf(self) -> Dict[str, Any]:
        """Extract data from general PDF files for multi-language analysis with text coordinates.
        Optimized for large PDF files with chunked processing."""
        data = {
            "text": "",
            "pages": [],
            "sections": [],
            "headers_footers": [],
            "page_count": 0,
            "text_elements": []  # New: store text elements with coordinates for annotation
        }
        
        # Extract full text from all pages with page-level tracking
        full_text = []
        page_texts = []
        all_text_elements = []
        
        # Process pages in chunks for memory efficiency with large PDFs
        chunk_size = 50  # Process 50 pages at a time
        total_pages = len(self.pdfplumber_pdf.pages)
        
        for chunk_start in range(0, total_pages, chunk_size):
            chunk_end = min(chunk_start + chunk_size, total_pages)
            
            for i in range(chunk_start, chunk_end):
                try:
                    page = self.pdfplumber_pdf.pages[i]
                    page_text = page.extract_text()
                    
                    if page_text:
                        full_text.append(page_text)
                        page_texts.append({
                            "page_number": i + 1,
                            "text": page_text,
                            "char_count": len(page_text)
                        })
                    
                    # Extract text with coordinates using PyMuPDF for annotation
                    pymupdf_page = self.pymupdf_pdf[i]
                    text_elements = self._extract_text_with_coordinates(pymupdf_page, i + 1)
                    all_text_elements.extend(text_elements)
                    
                except Exception as e:
                    # Log error but continue processing other pages
                    print(f"Error processing page {i + 1}: {e}")
                    continue
        
        data["text"] = " ".join(full_text)
        data["pages"] = page_texts
        data["page_count"] = total_pages
        data["text_elements"] = all_text_elements
        
        # Extract sections (basic section detection)
        data["sections"] = self._extract_sections()
        
        # Extract headers/footers
        data["headers_footers"] = self._extract_headers_footers()
        
        return data
    
    def _extract_text_with_coordinates(self, page, page_number: int) -> List[Dict[str, Any]]:
        """
        Extract text elements with precise coordinates for annotation.
        Uses PyMuPDF to get text positions (x0, y0, x1, y1).
        """
        text_elements = []
        
        # Get text blocks with their coordinates
        blocks = page.get_text("blocks")
        
        for block in blocks:
            if block[6] == 0:  # block type 0 = text
                x0, y0, x1, y1 = block[:4]
                text = block[4]
                
                if text.strip():
                    text_elements.append({
                        "page_number": page_number,
                        "text": text.strip(),
                        "x0": x0,
                        "y0": y0,
                        "x1": x1,
                        "y1": y1,
                        "width": x1 - x0,
                        "height": y1 - y0
                    })
        
        # Also get individual words for more precise annotation
        words = page.get_text("words")
        for word in words:
            x0, y0, x1, y1, word_text, block_no, block_type = word
            if word_text.strip():
                text_elements.append({
                    "page_number": page_number,
                    "text": word_text.strip(),
                    "x0": x0,
                    "y0": y0,
                    "x1": x1,
                    "y1": y1,
                    "width": x1 - x0,
                    "height": y1 - y0,
                    "is_word": True
                })
        
        return text_elements
    
    def find_text_coordinates(self, search_text: str, page_number: int = None) -> List[Dict[str, Any]]:
        """
        Find precise coordinates for a given text string.
        Returns list of matching text elements with coordinates.
        """
        matches = []
        
        for element in self.pymupdf_pdf:
            if page_number and element.number != page_number - 1:
                continue
            
            text_instances = element.search_for(search_text)
            for inst in text_instances:
                matches.append({
                    "page_number": element.number + 1,
                    "x0": inst.x0,
                    "y0": inst.y0,
                    "x1": inst.x1,
                    "y1": inst.y1,
                    "width": inst.width,
                    "height": inst.height
                })
        
        return matches


async def extract_pdf_data(file_path: str, file_type: str) -> Dict[str, Any]:
    """
    Main entry point for PDF extraction.
    
    Args:
        file_path: Path to PDF file
        file_type: Type of PDF (daily_report, mudlog_1in, mudlog_5in, general_pdf)
    
    Returns:
        Extracted data dictionary
    """
    async with PDFExtractor(file_path) as extractor:
        if file_type == "daily_report":
            return extractor.extract_daily_report()
        elif file_type in ["mudlog_1in", "mudlog_5in"]:
            return extractor.extract_mudlog()
        elif file_type == "general_pdf":
            return extractor.extract_general_pdf()
        else:
            raise ValueError(f"Unknown file type: {file_type}")
