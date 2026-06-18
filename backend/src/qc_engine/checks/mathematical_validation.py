from typing import Dict, Any, List, Optional
import re
from .base import CheckRunner, CheckOutput, CheckResult, CheckSeverity


class MathematicalValidationCheck(CheckRunner):
    """
    Check mathematical calculations in PDF text for correctness.
    Validates arithmetic operations and identifies calculation errors.
    Critical check with weight 15.
    """
    
    def __init__(self):
        super().__init__(weight=15.0, severity=CheckSeverity.CRITICAL)
    
    def get_check_name(self) -> str:
        return "mathematical_validation"
    
    def get_category(self) -> str:
        return "content_validation"
    
    async def run(self, data: Dict[str, Any]) -> CheckOutput:
        """
        Check mathematical calculations in extracted text.
        
        Expected data structure:
        {
            "files": {
                "daily_report": {"text": str, "sections": list},
                "mudlog_1in": {"text": str, "sections": list},
                "mudlog_5in": {"text": str, "sections": list}
            }
        }
        """
        try:
            files_data = data.get("files", {})
            
            if not files_data:
                return self._create_output(
                    CheckResult.FAIL,
                    "No file data provided for mathematical validation"
                )
            
            all_errors = []
            total_calculations = 0
            correct_calculations = 0
            
            # Check each file for mathematical expressions
            for file_type, file_data in files_data.items():
                if not file_data or not isinstance(file_data, dict):
                    continue
                
                # Extract text from file data
                text_content = self._extract_text_content(file_data)
                
                if not text_content:
                    continue
                
                # Get page information if available
                pages = file_data.get("pages", [])
                full_text = file_data.get("text", text_content)
                
                # Get text elements with coordinates for annotation
                text_elements = file_data.get("text_elements", [])
                
                # Find and validate mathematical expressions
                calculations = self._find_mathematical_expressions(text_content)
                total_calculations += len(calculations)
                
                for calc in calculations:
                    is_correct, expected_result = self._validate_calculation(calc)
                    
                    if is_correct:
                        correct_calculations += 1
                    else:
                        page_number = self._find_page_number(calc["expression"], pages, full_text)
                        coords = self._find_text_coordinates(calc["expression"], text_elements, page_number)
                        all_errors.append({
                            "file_type": file_type,
                            "expression": calc["expression"],
                            "given_result": calc["result"],
                            "expected_result": expected_result,
                            "context": calc.get("context", ""),
                            "page_number": page_number,
                            "x0": coords.get("x0") if coords else None,
                            "y0": coords.get("y0") if coords else None,
                            "x1": coords.get("x1") if coords else None,
                            "y1": coords.get("y1") if coords else None
                        })
            
            if total_calculations == 0:
                return self._create_output(
                    CheckResult.REVIEW,
                    "No mathematical calculations found in the documents",
                    metadata={"total_calculations": 0}
                )
            
            # Calculate accuracy score
            accuracy = (correct_calculations / total_calculations) * 100 if total_calculations > 0 else 0
            
            if accuracy >= 95:
                result = CheckResult.PASS
                detail = f"Mathematical validation passed: {correct_calculations}/{total_calculations} calculations correct ({accuracy:.1f}%)"
            elif accuracy >= 80:
                result = CheckResult.REVIEW
                detail = f"Mathematical validation needs review: {correct_calculations}/{total_calculations} calculations correct ({accuracy:.1f}%)"
            else:
                result = CheckResult.FAIL
                detail = f"Mathematical validation failed: {correct_calculations}/{total_calculations} calculations correct ({accuracy:.1f}%)"
            
            return self._create_output(
                result,
                detail,
                metadata={
                    "total_calculations": total_calculations,
                    "correct_calculations": correct_calculations,
                    "accuracy": accuracy,
                    "errors": all_errors
                }
            )
            
        except Exception as e:
            return self._create_output(
                CheckResult.FAIL,
                f"Mathematical validation check failed with error: {str(e)}"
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
    
    def _find_mathematical_expressions(self, text: str) -> List[Dict[str, Any]]:
        """
        Find mathematical expressions in text.
        Looks for patterns like: 333 + 5666 = 99999
        """
        calculations = []
        
        # Pattern for mathematical expressions with results
        # Matches: number operator number = result
        pattern = r'(\d+(?:\.\d+)?)\s*([+\-*/x])\s*(\d+(?:\.\d+)?)\s*=\s*(\d+(?:\.\d+)?)'
        
        matches = re.finditer(pattern, text, re.IGNORECASE)
        
        for match in matches:
            expression = match.group(0)
            operand1 = float(match.group(1))
            operator = match.group(2)
            operand2 = float(match.group(3))
            result = float(match.group(4))
            
            # Get context around the expression
            start = max(0, match.start() - 50)
            end = min(len(text), match.end() + 50)
            context = text[start:end].strip()
            
            calculations.append({
                "expression": expression,
                "operand1": operand1,
                "operator": operator,
                "operand2": operand2,
                "result": result,
                "context": context
            })
        
        return calculations
    
    def _validate_calculation(self, calc: Dict[str, Any]) -> tuple[bool, float]:
        """
        Validate a mathematical calculation.
        Returns (is_correct, expected_result).
        """
        operand1 = calc["operand1"]
        operator = calc["operator"]
        operand2 = calc["operand2"]
        given_result = calc["result"]
        
        # Calculate expected result
        if operator == '+':
            expected = operand1 + operand2
        elif operator == '-':
            expected = operand1 - operand2
        elif operator == '*' or operator.lower() == 'x':
            expected = operand1 * operand2
        elif operator == '/':
            if operand2 == 0:
                return False, 0
            expected = operand1 / operand2
        else:
            return False, 0
        
        # Check if result matches (allow small floating point errors)
        tolerance = 0.01
        is_correct = abs(given_result - expected) < tolerance
        
        return is_correct, expected
    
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
