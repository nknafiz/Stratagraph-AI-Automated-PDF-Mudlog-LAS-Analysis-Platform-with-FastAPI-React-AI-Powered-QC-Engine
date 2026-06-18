from typing import Dict, Any, List, Optional
import re
from langdetect import detect, LangDetectException
from textblob import TextBlob
from .base import CheckRunner, CheckOutput, CheckResult, CheckSeverity


class GrammarSpellingCheck(CheckRunner):
    """
    Check grammar and spelling errors in PDF text.
    Supports multiple languages including English and Bengali.
    Critical check with weight 20.
    """
    
    def __init__(self):
        super().__init__(weight=20.0, severity=CheckSeverity.CRITICAL)
    
    def get_check_name(self) -> str:
        return "grammar_spelling"
    
    def get_category(self) -> str:
        return "content_validation"
    
    async def run(self, data: Dict[str, Any]) -> CheckOutput:
        """
        Check grammar and spelling in extracted text.
        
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
                    "No file data provided for grammar and spelling check"
                )
            
            all_errors = []
            total_words = 0
            total_sentences = 0
            detected_languages = set()
            
            # Check each file for grammar and spelling issues
            for file_type, file_data in files_data.items():
                if not file_data or not isinstance(file_data, dict):
                    continue
                
                # Extract text from file data
                text_content = self._extract_text_content(file_data)
                
                if not text_content:
                    continue
                
                # Get page information if available
                pages = file_data.get("pages", [])
                
                # Get text elements with coordinates for annotation
                text_elements = file_data.get("text_elements", [])
                
                # Detect language
                try:
                    language = detect(text_content)
                    detected_languages.add(language)
                except LangDetectException:
                    language = "unknown"
                
                # Analyze text based on language
                errors = self._analyze_text(text_content, language, file_type, pages, text_elements)
                all_errors.extend(errors)
                
                # Count words and sentences
                words = len(text_content.split())
                sentences = len(re.split(r'[.!?]+', text_content))
                total_words += words
                total_sentences += sentences
            
            if total_words == 0:
                return self._create_output(
                    CheckResult.REVIEW,
                    "No text content found for grammar and spelling analysis",
                    metadata={"total_words": 0}
                )
            
            # Calculate error rate
            error_rate = (len(all_errors) / total_words) * 100 if total_words > 0 else 0
            
            # Determine result based on error rate
            if error_rate <= 2:
                result = CheckResult.PASS
                detail = f"Grammar and spelling check passed: {len(all_errors)} errors in {total_words} words ({error_rate:.2f}%)"
            elif error_rate <= 5:
                result = CheckResult.REVIEW
                detail = f"Grammar and spelling check needs review: {len(all_errors)} errors in {total_words} words ({error_rate:.2f}%)"
            else:
                result = CheckResult.FAIL
                detail = f"Grammar and spelling check failed: {len(all_errors)} errors in {total_words} words ({error_rate:.2f}%)"
            
            return self._create_output(
                result,
                detail,
                metadata={
                    "total_words": total_words,
                    "total_sentences": total_sentences,
                    "total_errors": len(all_errors),
                    "error_rate": error_rate,
                    "detected_languages": list(detected_languages),
                    "errors": all_errors[:50]  # Limit to first 50 errors
                }
            )
            
        except Exception as e:
            return self._create_output(
                CheckResult.FAIL,
                f"Grammar and spelling check failed with error: {str(e)}"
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
    
    def _analyze_text(self, text: str, language: str, file_type: str, pages: List[Dict[str, Any]] = None, text_elements: List[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Analyze text for grammar and spelling errors based on language.
        """
        errors = []
        
        # Clean text
        text = re.sub(r'\s+', ' ', text).strip()
        
        if language == 'en' or language == 'unknown':
            # English analysis using TextBlob
            errors.extend(self._analyze_english(text, file_type, pages, text_elements))
        elif language == 'bn':
            # Bengali analysis (basic pattern matching)
            errors.extend(self._analyze_bengali(text, file_type, pages, text_elements))
        else:
            # General analysis for other languages
            errors.extend(self._analyze_general(text, language, file_type, pages, text_elements))
        
        return errors
    
    def _analyze_english(self, text: str, file_type: str, pages: List[Dict[str, Any]] = None, text_elements: List[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Analyze English text for grammar and spelling errors with coordinates."""
        errors = []
        
        try:
            blob = TextBlob(text)
            
            # Check for spelling errors
            for word in blob.words:
                # Skip very short words and numbers
                if len(word) < 3 or word.isdigit():
                    continue
                
                # Check if word is misspelled
                corrected = word.correct()
                if word.lower() != corrected.lower():
                    page_number = self._find_page_number(word, pages, text)
                    coords = self._find_text_coordinates(word, text_elements, page_number)
                    errors.append({
                        "file_type": file_type,
                        "error_type": "spelling",
                        "original": word,
                        "suggestion": str(corrected),
                        "context": self._get_word_context(text, word),
                        "page_number": page_number,
                        "x0": coords.get("x0") if coords else None,
                        "y0": coords.get("y0") if coords else None,
                        "x1": coords.get("x1") if coords else None,
                        "y1": coords.get("y1") if coords else None
                    })
            
            # Check for common grammar issues
            grammar_patterns = [
                (r'\ba\s+[aeiou]\w+', "Use 'an' instead of 'a' before vowel"),
                (r'\ban\s+[^aeiou\W]\w+', "Use 'a' instead of 'an' before consonant"),
                (r'\btheir\s+is\b', "Should be 'there is'"),
                (r'\bthere\s+are\b', "Should be 'their are' (possessive)"),
                (r'\bit\'s\s+(?:own|self)\b', "Should be 'its' (possessive)"),
                (r'\byour\s+welcome\b', "Should be 'you're welcome'"),
                (r'\bcould\s+of\b', "Should be 'could have'"),
                (r'\bwould\s+of\b', "Should be 'would have'"),
                (r'\bshould\s+of\b', "Should be 'should have'"),
            ]
            
            for pattern, suggestion in grammar_patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    page_number = self._find_page_number(match.group(0), pages, text)
                    coords = self._find_text_coordinates(match.group(0), text_elements, page_number)
                    errors.append({
                        "file_type": file_type,
                        "error_type": "grammar",
                        "original": match.group(0),
                        "suggestion": suggestion,
                        "context": self._get_word_context(text, match.group(0)),
                        "page_number": page_number,
                        "x0": coords.get("x0") if coords else None,
                        "y0": coords.get("y0") if coords else None,
                        "x1": coords.get("x1") if coords else None,
                        "y1": coords.get("y1") if coords else None
                    })
            
        except Exception as e:
            # If TextBlob fails, fall back to basic pattern matching
            errors.extend(self._analyze_general(text, 'en', file_type, pages, text_elements))
        
        return errors
    
    def _analyze_bengali(self, text: str, file_type: str, pages: List[Dict[str, Any]] = None, text_elements: List[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Analyze Bengali text for basic errors with coordinates."""
        errors = []
        
        # Basic Bengali character validation
        bengali_pattern = r'[\u0980-\u09FF]+'
        
        # Check for mixed scripts (Bengali + Latin)
        if re.search(r'[a-zA-Z]', text) and re.search(bengali_pattern, text):
            page_number = self._find_page_number("mixed", pages, text)
            coords = self._find_text_coordinates("mixed", text_elements, page_number)
            errors.append({
                "file_type": file_type,
                "error_type": "formatting",
                "original": "mixed scripts",
                "suggestion": "Consider using consistent script (Bengali or Latin)",
                "context": "Document contains mixed Bengali and Latin characters",
                "page_number": page_number,
                "x0": coords.get("x0") if coords else None,
                "y0": coords.get("y0") if coords else None,
                "x1": coords.get("x1") if coords else None,
                "y1": coords.get("y1") if coords else None
            })
        
        # Check for common Bengali typing errors
        bengali_errors = [
            (r'করছেন', 'করছেন', "Check spelling"),
            (r'করবেন', 'করবেন', "Check spelling"),
            (r'হয়েছে', 'হয়েছে', "Check spelling"),
        ]
        
        for pattern, suggestion in bengali_errors:
            if re.search(pattern, text):
                page_number = self._find_page_number(pattern, pages, text)
                coords = self._find_text_coordinates(pattern, text_elements, page_number)
                errors.append({
                    "file_type": file_type,
                    "error_type": "spelling",
                    "original": pattern,
                    "suggestion": suggestion,
                    "context": "Bengali text may contain spelling errors",
                    "page_number": page_number,
                    "x0": coords.get("x0") if coords else None,
                    "y0": coords.get("y0") if coords else None,
                    "x1": coords.get("x1") if coords else None,
                    "y1": coords.get("y1") if coords else None
                })
        
        return errors
    
    def _analyze_general(self, text: str, language: str, file_type: str, pages: List[Dict[str, Any]] = None, text_elements: List[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """General text analysis for unsupported languages with coordinates."""
        errors = []
        
        # Check for repeated words
        repeated_pattern = r'\b(\w+)\s+\1\b'
        matches = re.finditer(repeated_pattern, text, re.IGNORECASE)
        for match in matches:
            page_number = self._find_page_number(match.group(0), pages, text)
            coords = self._find_text_coordinates(match.group(0), text_elements, page_number)
            errors.append({
                "file_type": file_type,
                "error_type": "repetition",
                "original": match.group(0),
                "suggestion": "Remove repeated word",
                "context": self._get_word_context(text, match.group(0)),
                "page_number": page_number,
                "x0": coords.get("x0") if coords else None,
                "y0": coords.get("y0") if coords else None,
                "x1": coords.get("x1") if coords else None,
                "y1": coords.get("y1") if coords else None
            })
        
        # Check for excessive whitespace
        if re.search(r'\s{3,}', text):
            page_number = self._find_page_number("whitespace", pages, text)
            coords = self._find_text_coordinates("  ", text_elements, page_number)
            errors.append({
                "file_type": file_type,
                "error_type": "formatting",
                "original": "excessive whitespace",
                "suggestion": "Remove extra spaces",
                "context": "Document contains excessive whitespace",
                "page_number": page_number,
                "x0": coords.get("x0") if coords else None,
                "y0": coords.get("y0") if coords else None,
                "x1": coords.get("x1") if coords else None,
                "y1": coords.get("y1") if coords else None
            })
        
        # Check for missing punctuation at sentence end
        sentences = re.split(r'[.!?]', text)
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) > 20 and not sentence[-1] in '.!?':
                page_number = self._find_page_number(sentence[:20], pages, text)
                coords = self._find_text_coordinates(sentence[:20], text_elements, page_number)
                errors.append({
                    "file_type": file_type,
                    "error_type": "punctuation",
                    "original": sentence[:50] + "...",
                    "suggestion": "Add punctuation at end of sentence",
                    "context": sentence,
                    "page_number": page_number,
                    "x0": coords.get("x0") if coords else None,
                    "y0": coords.get("y0") if coords else None,
                    "x1": coords.get("x1") if coords else None,
                    "y1": coords.get("y1") if coords else None
                })
        
        return errors
    
    def _get_word_context(self, text: str, word: str, context_length: int = 30) -> str:
        """Get context around a word."""
        index = text.lower().find(word.lower())
        if index == -1:
            return ""
        
        start = max(0, index - context_length)
        end = min(len(text), index + len(word) + context_length)
        
        return text[start:end]
    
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
