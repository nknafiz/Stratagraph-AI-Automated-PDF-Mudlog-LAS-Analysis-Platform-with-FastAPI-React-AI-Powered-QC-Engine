from typing import Dict, Any, List, Optional
import re
from .base import CheckRunner, CheckOutput, CheckResult, CheckSeverity


class FormattingCheck(CheckRunner):
    """
    Check formatting issues in PDF text.
    Detects inconsistent formatting, layout issues, and document structure problems.
    Major check with weight 15.
    """
    
    def __init__(self):
        super().__init__(weight=15.0, severity=CheckSeverity.MAJOR)
    
    def get_check_name(self) -> str:
        return "formatting"
    
    def get_category(self) -> str:
        return "formatting"
    
    async def run(self, data: Dict[str, Any]) -> CheckOutput:
        """
        Check formatting issues in extracted text.
        
        Expected data structure:
        {
            "files": {
                "daily_report": {"text": str, "sections": list},
                "mudlog_1in": {"text": str, "sections": list},
                "mudlog_5in": {"text": str, "sections": list},
                "general_pdf": {"text": str}
            }
        }
        """
        try:
            files_data = data.get("files", {})
            
            if not files_data:
                return self._create_output(
                    CheckResult.FAIL,
                    "No file data provided for formatting check"
                )
            
            all_issues = []
            total_pages = 0
            total_sections = 0
            
            # Check each file for formatting issues
            for file_type, file_data in files_data.items():
                if not file_data or not isinstance(file_data, dict):
                    continue
                
                # Extract text from file data
                text_content = self._extract_text_content(file_data)
                
                if not text_content:
                    continue
                
                # Analyze formatting
                issues = self._analyze_formatting(text_content, file_type, file_data)
                all_issues.extend(issues)
                
                # Count sections
                sections = file_data.get("sections", [])
                total_sections += len(sections)
                
                # Estimate pages (rough estimate based on text length)
                total_pages += max(1, len(text_content) // 2000)
            
            if total_pages == 0:
                return self._create_output(
                    CheckResult.REVIEW,
                    "No content found for formatting analysis",
                    metadata={"total_pages": 0}
                )
            
            # Calculate issue rate
            issue_rate = (len(all_issues) / total_pages) if total_pages > 0 else 0
            
            # Determine result based on issue rate
            if issue_rate <= 3:
                result = CheckResult.PASS
                detail = f"Formatting check passed: {len(all_issues)} issues in {total_pages} pages ({issue_rate:.2f} issues/page)"
            elif issue_rate <= 7:
                result = CheckResult.REVIEW
                detail = f"Formatting check needs review: {len(all_issues)} issues in {total_pages} pages ({issue_rate:.2f} issues/page)"
            else:
                result = CheckResult.FAIL
                detail = f"Formatting check failed: {len(all_issues)} issues in {total_pages} pages ({issue_rate:.2f} issues/page)"
            
            return self._create_output(
                result,
                detail,
                metadata={
                    "total_pages": total_pages,
                    "total_sections": total_sections,
                    "total_issues": len(all_issues),
                    "issue_rate": issue_rate,
                    "issues": all_issues[:50]  # Limit to first 50 issues
                }
            )
            
        except Exception as e:
            return self._create_output(
                CheckResult.FAIL,
                f"Formatting check failed with error: {str(e)}"
            )
    
    def _extract_text_content(self, file_data: Dict[str, Any]) -> str:
        """Extract all text content from file data."""
        text_parts = []
        
        # Direct text field
        if "text" in file_data and file_data["text"]:
            text_parts.append(file_data["text"])
        
        # Text from sections
        if "sections" in file_data and file_data["sections"]:
            for section in file_data["sections"]:
                if isinstance(section, str):
                    text_parts.append(section)
                elif isinstance(section, dict) and "text" in section:
                    text_parts.append(section["text"])
        
        # Text from drilling parameters
        if "drilling_parameters" in file_data and file_data["drilling_parameters"]:
            for param in file_data["drilling_parameters"]:
                if isinstance(param, dict):
                    text_parts.append(str(param))
        
        return " ".join(text_parts)
    
    def _analyze_formatting(self, text: str, file_type: str, file_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Analyze text for formatting issues with coordinates."""
        issues = []
        
        # Clean text for analysis
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Get page information if available
        pages = file_data.get("pages", [])
        
        # Get text elements with coordinates for annotation
        text_elements = file_data.get("text_elements", [])
        
        # Check for various formatting issues
        issues.extend(self._check_whitespace(text, file_type, pages, text_elements))
        issues.extend(self._check_line_breaks(text, file_type, pages, text_elements))
        issues.extend(self._check_punctuation(text, file_type, pages, text_elements))
        issues.extend(self._check_capitalization(text, file_type, pages, text_elements))
        issues.extend(self._check_number_formatting(text, file_type, pages, text_elements))
        issues.extend(self._check_date_formatting(text, file_type, pages, text_elements))
        issues.extend(self._check_table_formatting(file_data, file_type))
        issues.extend(self._check_header_consistency(file_data, file_type))
        
        return issues
    
    def _check_whitespace(self, text: str, file_type: str, pages: List[Dict[str, Any]] = None, text_elements: List[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Check for whitespace issues with coordinates."""
        issues = []
        
        # Check for multiple spaces
        if re.search(r' {2,}', text):
            page_number = self._find_page_number("  ", pages, text)
            coords = self._find_text_coordinates("  ", text_elements, page_number)
            issues.append({
                "file_type": file_type,
                "issue_type": "whitespace",
                "description": "Multiple consecutive spaces found",
                "severity": "minor",
                "suggestion": "Replace multiple spaces with single space",
                "page_number": page_number,
                "x0": coords.get("x0") if coords else None,
                "y0": coords.get("y0") if coords else None,
                "x1": coords.get("x1") if coords else None,
                "y1": coords.get("y1") if coords else None
            })
        
        # Check for tabs vs spaces inconsistency
        if '\t' in text:
            page_number = self._find_page_number("\t", pages, text)
            coords = self._find_text_coordinates("\t", text_elements, page_number)
            issues.append({
                "file_type": file_type,
                "issue_type": "whitespace",
                "description": "Tab characters found (inconsistent with spaces)",
                "severity": "minor",
                "suggestion": "Use consistent spacing (tabs or spaces, not both)",
                "page_number": page_number,
                "x0": coords.get("x0") if coords else None,
                "y0": coords.get("y0") if coords else None,
                "x1": coords.get("x1") if coords else None,
                "y1": coords.get("y1") if coords else None
            })
        
        # Check for trailing spaces
        lines = text.split('\n')
        trailing_space_lines = [i for i, line in enumerate(lines) if line.endswith(' ')]
        if len(trailing_space_lines) > 5:
            page_number = self._find_page_number("trailing", pages, text)
            coords = self._find_text_coordinates(" ", text_elements, page_number)
            issues.append({
                "file_type": file_type,
                "issue_type": "whitespace",
                "description": f"Trailing spaces found in {len(trailing_space_lines)} lines",
                "severity": "minor",
                "suggestion": "Remove trailing spaces from lines",
                "page_number": page_number,
                "x0": coords.get("x0") if coords else None,
                "y0": coords.get("y0") if coords else None,
                "x1": coords.get("x1") if coords else None,
                "y1": coords.get("y1") if coords else None
            })
        
        return issues
    
    def _check_line_breaks(self, text: str, file_type: str, pages: List[Dict[str, Any]] = None, text_elements: List[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Check for line break issues with coordinates."""
        issues = []
        
        # Check for inconsistent line endings
        if '\r\n' in text and '\n' in text:
            page_number = self._find_page_number("\r\n", pages, text)
            coords = self._find_text_coordinates("\r\n", text_elements, page_number)
            issues.append({
                "file_type": file_type,
                "issue_type": "line_breaks",
                "description": "Mixed line ending styles (CRLF and LF)",
                "severity": "minor",
                "suggestion": "Use consistent line ending style",
                "page_number": page_number,
                "x0": coords.get("x0") if coords else None,
                "y0": coords.get("y0") if coords else None,
                "x1": coords.get("x1") if coords else None,
                "y1": coords.get("y1") if coords else None
            })
        
        # Check for orphaned words (single words on lines)
        lines = text.split('\n')
        orphaned_count = sum(1 for line in lines if len(line.split()) == 1 and len(line) < 20)
        if orphaned_count > len(lines) * 0.1:  # More than 10% orphaned
            page_number = self._find_page_number("orphaned", pages, text)
            coords = self._find_text_coordinates("orphaned", text_elements, page_number)
            issues.append({
                "file_type": file_type,
                "issue_type": "line_breaks",
                "description": f"High number of orphaned words ({orphaned_count} lines)",
                "severity": "minor",
                "suggestion": "Review line breaks to reduce orphaned words",
                "page_number": page_number,
                "x0": coords.get("x0") if coords else None,
                "y0": coords.get("y0") if coords else None,
                "x1": coords.get("x1") if coords else None,
                "y1": coords.get("y1") if coords else None
            })
        
        return issues
    
    def _check_punctuation(self, text: str, file_type: str, pages: List[Dict[str, Any]] = None, text_elements: List[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Check for punctuation issues with coordinates."""
        issues = []
        
        # Check for missing punctuation at sentence ends
        sentences = re.split(r'[.!?]', text)
        missing_punct = [s for s in sentences if len(s.strip()) > 20]
        if len(missing_punct) > len(sentences) * 0.2:  # More than 20% missing
            page_number = self._find_page_number("punctuation", pages, text)
            coords = self._find_text_coordinates("punctuation", text_elements, page_number)
            issues.append({
                "file_type": file_type,
                "issue_type": "punctuation",
                "description": f"Possible missing punctuation in {len(missing_punct)} sentences",
                "severity": "minor",
                "suggestion": "Review sentence endings for proper punctuation",
                "page_number": page_number,
                "x0": coords.get("x0") if coords else None,
                "y0": coords.get("y0") if coords else None,
                "x1": coords.get("x1") if coords else None,
                "y1": coords.get("y1") if coords else None
            })
        
        # Check for double punctuation
        if re.search(r'[.!?]{2,}', text):
            page_number = self._find_page_number("..", pages, text)
            coords = self._find_text_coordinates("..", text_elements, page_number)
            issues.append({
                "file_type": file_type,
                "issue_type": "punctuation",
                "description": "Double punctuation marks found",
                "severity": "minor",
                "suggestion": "Remove duplicate punctuation marks",
                "page_number": page_number,
                "x0": coords.get("x0") if coords else None,
                "y0": coords.get("y0") if coords else None,
                "x1": coords.get("x1") if coords else None,
                "y1": coords.get("y1") if coords else None
            })
        
        # Check for space before punctuation
        if re.search(r'\s+[.,!?;:)]', text):
            page_number = self._find_page_number(" .", pages, text)
            coords = self._find_text_coordinates(" .", text_elements, page_number)
            issues.append({
                "file_type": file_type,
                "issue_type": "punctuation",
                "description": "Spaces found before punctuation marks",
                "severity": "minor",
                "suggestion": "Remove spaces before punctuation",
                "page_number": page_number,
                "x0": coords.get("x0") if coords else None,
                "y0": coords.get("y0") if coords else None,
                "x1": coords.get("x1") if coords else None,
                "y1": coords.get("y1") if coords else None
            })
        
        # Check for missing space after punctuation
        if re.search(r'[.,!?;:](?=[a-zA-Z])', text):
            page_number = self._find_page_number(".,", pages, text)
            coords = self._find_text_coordinates(".,", text_elements, page_number)
            issues.append({
                "file_type": file_type,
                "issue_type": "punctuation",
                "description": "Missing spaces after punctuation marks",
                "severity": "minor",
                "suggestion": "Add spaces after punctuation marks",
                "page_number": page_number,
                "x0": coords.get("x0") if coords else None,
                "y0": coords.get("y0") if coords else None,
                "x1": coords.get("x1") if coords else None,
                "y1": coords.get("y1") if coords else None
            })
        
        return issues
    
    def _check_capitalization(self, text: str, file_type: str, pages: List[Dict[str, Any]] = None, text_elements: List[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Check for capitalization issues with coordinates."""
        issues = []
        
        # Check for sentences starting with lowercase
        sentences = re.split(r'[.!?]\s+', text)
        lowercase_starts = [s for s in sentences if s and s[0].islower()]
        if len(lowercase_starts) > len(sentences) * 0.1:  # More than 10%
            page_number = self._find_page_number("lowercase", pages, text)
            coords = self._find_text_coordinates("lowercase", text_elements, page_number)
            issues.append({
                "file_type": file_type,
                "issue_type": "capitalization",
                "description": f"{len(lowercase_starts)} sentences start with lowercase",
                "severity": "minor",
                "suggestion": "Capitalize first letter of sentences",
                "page_number": page_number,
                "x0": coords.get("x0") if coords else None,
                "y0": coords.get("y0") if coords else None,
                "x1": coords.get("x1") if coords else None,
                "y1": coords.get("y1") if coords else None
            })
        
        # Check for all caps words (except acronyms)
        words = text.split()
        all_caps = [w for w in words if w.isupper() and len(w) > 2 and not w.endswith('.')]
        if len(all_caps) > len(words) * 0.05:  # More than 5%
            page_number = self._find_page_number("CAPS", pages, text)
            coords = self._find_text_coordinates("CAPS", text_elements, page_number)
            issues.append({
                "file_type": file_type,
                "issue_type": "capitalization",
                "description": f"Excessive use of all caps ({len(all_caps)} words)",
                "severity": "minor",
                "suggestion": "Use title case or sentence case instead of all caps",
                "page_number": page_number,
                "x0": coords.get("x0") if coords else None,
                "y0": coords.get("y0") if coords else None,
                "x1": coords.get("x1") if coords else None,
                "y1": coords.get("y1") if coords else None
            })
        
        # Check for inconsistent title case in headings
        # This is a basic check - real implementation would need heading detection
        if re.search(r'[A-Z][a-z]+\s+[a-z]+', text):  # Title case followed by lowercase
            page_number = self._find_page_number("Title", pages, text)
            coords = self._find_text_coordinates("Title", text_elements, page_number)
            issues.append({
                "file_type": file_type,
                "issue_type": "capitalization",
                "description": "Possible inconsistent capitalization in headings",
                "severity": "minor",
                "suggestion": "Use consistent capitalization style for headings",
                "page_number": page_number,
                "x0": coords.get("x0") if coords else None,
                "y0": coords.get("y0") if coords else None,
                "x1": coords.get("x1") if coords else None,
                "y1": coords.get("y1") if coords else None
            })
        
        return issues
    
    def _check_number_formatting(self, text: str, file_type: str, pages: List[Dict[str, Any]] = None, text_elements: List[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Check for number formatting issues with coordinates."""
        issues = []
        
        # Check for inconsistent decimal separators
        has_comma_decimal = bool(re.search(r'\d,\d{3}', text))  # European style
        has_dot_decimal = bool(re.search(r'\d\.\d+', text))  # US style
        
        if has_comma_decimal and has_dot_decimal:
            page_number = self._find_page_number(",", pages, text)
            coords = self._find_text_coordinates(",", text_elements, page_number)
            issues.append({
                "file_type": file_type,
                "issue_type": "number_formatting",
                "description": "Inconsistent decimal separators (comma and dot)",
                "severity": "minor",
                "suggestion": "Use consistent decimal separator style",
                "page_number": page_number,
                "x0": coords.get("x0") if coords else None,
                "y0": coords.get("y0") if coords else None,
                "x1": coords.get("x1") if coords else None,
                "y1": coords.get("y1") if coords else None
            })
        
        # Check for inconsistent thousand separators
        thousand_patterns = [
            r'\d{1,3}(,\d{3})+',  # Comma separator
            r'\d{1,3}(.\d{3})+',  # Dot separator (European)
            r'\d{1,3}( \d{3})+',  # Space separator
        ]
        
        used_patterns = [bool(re.search(pattern, text)) for pattern in thousand_patterns]
        if sum(used_patterns) > 1:
            page_number = self._find_page_number("1000", pages, text)
            coords = self._find_text_coordinates("1000", text_elements, page_number)
            issues.append({
                "file_type": file_type,
                "issue_type": "number_formatting",
                "description": "Inconsistent thousand separators",
                "severity": "minor",
                "suggestion": "Use consistent thousand separator style",
                "page_number": page_number,
                "x0": coords.get("x0") if coords else None,
                "y0": coords.get("y0") if coords else None,
                "x1": coords.get("x1") if coords else None,
                "y1": coords.get("y1") if coords else None
            })
        
        # Check for mixed number formats (digits vs words)
        # This is a basic check
        if re.search(r'\d+\s*(?:one|two|three|four|five|six|seven|eight|nine|ten)', text, re.IGNORECASE):
            page_number = self._find_page_number("1 one", pages, text)
            coords = self._find_text_coordinates("1 one", text_elements, page_number)
            issues.append({
                "file_type": file_type,
                "issue_type": "number_formatting",
                "description": "Mixed number formats (digits and words)",
                "severity": "minor",
                "suggestion": "Use consistent number format (digits or words)",
                "page_number": page_number,
                "x0": coords.get("x0") if coords else None,
                "y0": coords.get("y0") if coords else None,
                "x1": coords.get("x1") if coords else None,
                "y1": coords.get("y1") if coords else None
            })
        
        return issues
    
    def _check_date_formatting(self, text: str, file_type: str, pages: List[Dict[str, Any]] = None, text_elements: List[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Check for date formatting issues with coordinates."""
        issues = []
        
        # Common date patterns
        date_patterns = [
            (r'\d{4}-\d{2}-\d{2}', 'YYYY-MM-DD'),
            (r'\d{2}/\d{2}/\d{4}', 'MM/DD/YYYY'),
            (r'\d{2}-\d{2}-\d{4}', 'MM-DD-YYYY'),
            (r'\d{2}/\d{2}/\d{2}', 'MM/DD/YY'),
            (r'\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4}', 'DD Month YYYY'),
        ]
        
        found_formats = []
        for pattern, format_name in date_patterns:
            if re.search(pattern, text):
                found_formats.append(format_name)
        
        if len(found_formats) > 1:
            page_number = self._find_page_number("2024", pages, text)
            coords = self._find_text_coordinates("2024", text_elements, page_number)
            issues.append({
                "file_type": file_type,
                "issue_type": "date_formatting",
                "description": f"Inconsistent date formats: {', '.join(found_formats)}",
                "severity": "minor",
                "suggestion": "Use consistent date format throughout document",
                "page_number": page_number,
                "x0": coords.get("x0") if coords else None,
                "y0": coords.get("y0") if coords else None,
                "x1": coords.get("x1") if coords else None,
                "y1": coords.get("y1") if coords else None
            })
        
        return issues
    
    def _check_table_formatting(self, file_data: Dict[str, Any], file_type: str) -> List[Dict[str, Any]]:
        """Check for table formatting issues."""
        issues = []
        
        # Check if drilling parameters exist (table data)
        drilling_params = file_data.get("drilling_parameters", [])
        
        if drilling_params:
            # Check for inconsistent column counts
            if len(drilling_params) > 1:
                first_param_keys = set(drilling_params[0].keys()) if isinstance(drilling_params[0], dict) else set()
                inconsistent = False
                
                for param in drilling_params[1:]:
                    if isinstance(param, dict):
                        current_keys = set(param.keys())
                        if current_keys != first_param_keys:
                            inconsistent = True
                            break
                
                if inconsistent:
                    issues.append({
                        "file_type": file_type,
                        "issue_type": "table_formatting",
                        "description": "Inconsistent table columns detected",
                        "severity": "major",
                        "suggestion": "Ensure all table rows have consistent columns"
                    })
            
            # Check for missing values
            missing_count = sum(1 for param in drilling_params if isinstance(param, dict) and None in param.values())
            if missing_count > len(drilling_params) * 0.1:  # More than 10% missing
                issues.append({
                    "file_type": file_type,
                    "issue_type": "table_formatting",
                    "description": f"High number of missing table values ({missing_count} cells)",
                    "severity": "major",
                    "suggestion": "Review and fill missing table values"
                })
        
        return issues
    
    def _check_header_consistency(self, file_data: Dict[str, Any], file_type: str) -> List[Dict[str, Any]]:
        """Check for header/footer consistency."""
        issues = []
        
        headers_footers = file_data.get("headers_footers", [])
        
        if headers_footers:
            # Check for inconsistent headers across pages
            if len(headers_footers) > 1:
                first_header = headers_footers[0].get("header", {})
                inconsistent_headers = 0
                
                for hf in headers_footers[1:]:
                    current_header = hf.get("header", {})
                    if current_header != first_header:
                        inconsistent_headers += 1
                
                if inconsistent_headers > len(headers_footers) * 0.3:  # More than 30% inconsistent
                    issues.append({
                        "file_type": file_type,
                        "issue_type": "header_consistency",
                        "description": f"Inconsistent headers across {inconsistent_headers} pages",
                        "severity": "minor",
                        "suggestion": "Ensure consistent headers across all pages"
                    })
            
            # Check for inconsistent page numbering
            page_numbers = []
            for hf in headers_footers:
                footer = hf.get("footer", {})
                page_num = footer.get("page_number")
                if page_num:
                    page_numbers.append(page_num)
            
            if len(page_numbers) > 1:
                # Check if page numbers are sequential
                try:
                    extracted_numbers = []
                    for pn in page_numbers:
                        # Extract number from page number string
                        match = re.search(r'\d+', str(pn))
                        if match:
                            extracted_numbers.append(int(match.group()))
                    
                    if extracted_numbers:
                        # Check for gaps
                        for i in range(1, len(extracted_numbers)):
                            if extracted_numbers[i] - extracted_numbers[i-1] > 1:
                                issues.append({
                                    "file_type": file_type,
                                    "issue_type": "page_numbering",
                                    "description": "Non-sequential page numbering detected",
                                    "severity": "minor",
                                    "suggestion": "Ensure page numbers are sequential"
                                })
                                break
                except Exception:
                    pass  # Skip if page number parsing fails
        
        return issues
    
    def _find_page_number(self, search_text: str, pages: List[Dict[str, Any]], full_text: str) -> int:
        """Find the page number where a piece of text appears."""
        if not pages:
            return 1  # Default to page 1 if no page info
        
        # Find the position of the search text in the full text
        search_pos = full_text.lower().find(search_text.lower())
        if search_pos == -1:
            return 1  # Default to page 1 if not found
        
        # Calculate which page this position falls into
        char_count = 0
        for page in pages:
            char_count += page.get("char_count", 0)
            if search_pos < char_count:
                return page.get("page_number", 1)
        
        return len(pages)  # Default to last page if not found in any page
    
    def _find_text_coordinates(self, search_text: str, text_elements: List[Dict[str, Any]], page_number: int) -> Optional[Dict[str, float]]:
        """Find precise coordinates for a text element."""
        if not text_elements:
            return None
        
        # Search for the text in elements on the specified page
        for element in text_elements:
            if element.get("page_number") == page_number:
                element_text = element.get("text", "")
                # Check if the search text is contained in this element
                if search_text.lower() in element_text.lower():
                    return {
                        "x0": element.get("x0"),
                        "y0": element.get("y0"),
                        "x1": element.get("x1"),
                        "y1": element.get("y1")
                    }
        
        # If not found on specific page, search all elements
        for element in text_elements:
            element_text = element.get("text", "")
            if search_text.lower() in element_text.lower():
                return {
                    "x0": element.get("x0"),
                    "y0": element.get("y0"),
                    "x1": element.get("x1"),
                    "y1": element.get("y1")
                }
        
        return None
