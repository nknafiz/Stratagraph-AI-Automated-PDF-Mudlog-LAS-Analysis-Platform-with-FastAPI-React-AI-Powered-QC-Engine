#!/usr/bin/env python3
"""
PDF Analysis CLI Tool
Analyzes PDF files for grammar, spelling, formatting, and mathematical errors.
Supports multiple languages including English and Bengali.
"""

import sys
import os
import argparse
import json
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List
import pdfplumber
import fitz  # PyMuPDF
from langdetect import detect, LangDetectException
from textblob import TextBlob
import re

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from qc_engine.checks.grammar_spelling import GrammarSpellingCheck
from qc_engine.checks.formatting import FormattingCheck
from qc_engine.checks.mathematical_validation import MathematicalValidationCheck


class PDFAnalyzer:
    """Analyzes PDF files for quality issues."""
    
    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path
        self.pdf_name = Path(pdf_path).name
        self.text_content = ""
        self.page_count = 0
        self.detected_languages = set()
        self.analysis_results = {}
    
    def extract_text(self) -> str:
        """Extract text from PDF using pdfplumber and PyMuPDF."""
        print(f"Extracting text from {self.pdf_name}...")
        
        try:
            # Try pdfplumber first
            with pdfplumber.open(self.pdf_path) as pdf:
                self.page_count = len(pdf.pages)
                text_parts = []
                
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)
                
                self.text_content = " ".join(text_parts)
        except Exception as e:
            print(f"Error with pdfplumber: {e}")
            # Fallback to PyMuPDF
            try:
                doc = fitz.open(self.pdf_path)
                self.page_count = len(doc)
                text_parts = []
                
                for page in doc:
                    text_parts.append(page.get_text())
                
                self.text_content = " ".join(text_parts)
                doc.close()
            except Exception as e2:
                print(f"Error with PyMuPDF: {e2}")
                raise Exception(f"Failed to extract text from PDF: {e2}")
        
        print(f"Extracted {len(self.text_content)} characters from {self.page_count} pages")
        return self.text_content
    
    def detect_language(self) -> List[str]:
        """Detect language(s) in the text."""
        print("Detecting language(s)...")
        
        try:
            # Split text into chunks for better detection
            chunks = [self.text_content[i:i+1000] for i in range(0, len(self.text_content), 1000)]
            
            for chunk in chunks:
                if len(chunk.strip()) > 50:  # Only analyze substantial chunks
                    try:
                        lang = detect(chunk)
                        self.detected_languages.add(lang)
                    except LangDetectException:
                        pass
            
            if not self.detected_languages:
                self.detected_languages.add("unknown")
            
            print(f"Detected languages: {', '.join(self.detected_languages)}")
            return list(self.detected_languages)
        except Exception as e:
            print(f"Error detecting language: {e}")
            self.detected_languages.add("unknown")
            return ["unknown"]
    
    def detect_document_type(self) -> str:
        """Detect document type based on content."""
        print("Detecting document type...")
        
        text_lower = self.text_content.lower()
        
        # Check for various document types
        if any(keyword in text_lower for keyword in ['abstract', 'introduction', 'methodology', 'results', 'conclusion', 'references']):
            doc_type = "Research Paper"
        elif any(keyword in text_lower for keyword in ['technical', 'specification', 'manual', 'guide']):
            doc_type = "Technical Document"
        elif any(keyword in text_lower for keyword in ['report', 'summary', 'analysis']):
            doc_type = "Report"
        elif any(keyword in text_lower for keyword in ['invoice', 'bill', 'receipt']):
            doc_type = "Financial Document"
        elif any(keyword in text_lower for keyword in ['contract', 'agreement', 'legal']):
            doc_type = "Legal Document"
        else:
            doc_type = "General Document"
        
        print(f"Detected document type: {doc_type}")
        return doc_type
    
    async def analyze_grammar_spelling(self) -> Dict[str, Any]:
        """Analyze grammar and spelling."""
        print("Analyzing grammar and spelling...")
        
        check = GrammarSpellingCheck()
        
        # Prepare data in the format expected by the check
        data = {
            "files": {
                "general_pdf": {
                    "text": self.text_content,
                    "sections": []
                }
            }
        }
        
        result = await check.run(data)
        
        # Extract relevant information
        metadata = result.metadata or {}
        
        return {
            "score": metadata.get("accuracy", 0),
            "total_errors": metadata.get("total_errors", 0),
            "total_words": metadata.get("total_words", 0),
            "error_rate": metadata.get("error_rate", 0),
            "errors": metadata.get("errors", [])[:20],  # Limit to first 20
            "result": result.result.value,
            "detail": result.detail
        }
    
    async def analyze_formatting(self) -> Dict[str, Any]:
        """Analyze formatting."""
        print("Analyzing formatting...")
        
        check = FormattingCheck()
        
        # Prepare data in the format expected by the check
        data = {
            "files": {
                "general_pdf": {
                    "text": self.text_content,
                    "sections": [],
                    "headers_footers": []
                }
            }
        }
        
        result = await check.run(data)
        
        # Extract relevant information
        metadata = result.metadata or {}
        
        return {
            "score": max(0, 100 - metadata.get("issue_rate", 0) * 10),  # Convert issue rate to score
            "total_issues": metadata.get("total_issues", 0),
            "total_pages": metadata.get("total_pages", self.page_count),
            "issue_rate": metadata.get("issue_rate", 0),
            "issues": metadata.get("issues", [])[:20],  # Limit to first 20
            "result": result.result.value,
            "detail": result.detail
        }
    
    async def analyze_mathematics(self) -> Dict[str, Any]:
        """Analyze mathematical expressions."""
        print("Analyzing mathematical expressions...")
        
        check = MathematicalValidationCheck()
        
        # Prepare data in the format expected by the check
        data = {
            "files": {
                "general_pdf": {
                    "text": self.text_content,
                    "sections": []
                }
            }
        }
        
        result = await check.run(data)
        
        # Extract relevant information
        metadata = result.metadata or {}
        
        return {
            "score": metadata.get("accuracy", 0),
            "total_calculations": metadata.get("total_calculations", 0),
            "correct_calculations": metadata.get("correct_calculations", 0),
            "errors": metadata.get("errors", [])[:20],  # Limit to first 20
            "result": result.result.value,
            "detail": result.detail
        }
    
    def calculate_overall_score(self, grammar_score: float, spelling_score: float, 
                               math_score: float, formatting_score: float) -> Dict[str, Any]:
        """Calculate overall score and determine status."""
        # Weight the scores
        weights = {
            "grammar": 0.3,
            "spelling": 0.25,
            "math": 0.2,
            "formatting": 0.25
        }
        
        overall_score = (
            grammar_score * weights["grammar"] +
            spelling_score * weights["spelling"] +
            math_score * weights["math"] +
            formatting_score * weights["formatting"]
        )
        
        # Determine status
        if overall_score >= 85:
            status = "PASS"
        elif overall_score >= 60:
            status = "REVIEW"
        else:
            status = "FAIL"
        
        return {
            "overall_score": round(overall_score, 1),
            "status": status
        }
    
    async def analyze(self) -> Dict[str, Any]:
        """Run complete analysis."""
        print(f"\n{'='*50}")
        print("PDF ANALYSIS REPORT")
        print(f"{'='*50}\n")
        
        # Extract text
        self.extract_text()
        
        if not self.text_content:
            print("Error: No text could be extracted from the PDF")
            return None
        
        # Detect language
        languages = self.detect_language()
        
        # Detect document type
        doc_type = self.detect_document_type()
        
        # Run analyses
        grammar_result = await self.analyze_grammar_spelling()
        formatting_result = await self.analyze_formatting()
        math_result = await self.analyze_mathematics()
        
        # Calculate scores
        grammar_score = grammar_result["score"]
        formatting_score = formatting_result["score"]
        math_score = math_result["score"]
        spelling_score = grammar_score  # Grammar and spelling are combined in the check
        
        # Calculate overall score
        overall_result = self.calculate_overall_score(
            grammar_score, spelling_score, math_score, formatting_score
        )
        
        # Compile results
        self.analysis_results = {
            "file_name": self.pdf_name,
            "file_path": str(self.pdf_path),
            "page_count": self.page_count,
            "detected_languages": languages,
            "document_type": doc_type,
            "grammar_score": round(grammar_score, 1),
            "spelling_score": round(spelling_score, 1),
            "math_score": round(math_score, 1),
            "formatting_score": round(formatting_score, 1),
            "overall_score": overall_result["overall_score"],
            "status": overall_result["status"],
            "grammar_result": grammar_result,
            "formatting_result": formatting_result,
            "math_result": math_result,
            "analyzed_at": datetime.now().isoformat()
        }
        
        return self.analysis_results
    
    def print_report(self):
        """Print analysis report to console."""
        if not self.analysis_results:
            return
        
        r = self.analysis_results
        
        print(f"File: {r['file_name']}")
        print(f"Pages: {r['page_count']}")
        print()
        print("Detected Language:")
        for lang in r['detected_languages']:
            print(f"- {lang.upper()}")
        print()
        print("Document Type:")
        print(f"- {r['document_type']}")
        print()
        print(f"Grammar Score: {r['grammar_score']}%")
        print(f"Spelling Score: {r['spelling_score']}%")
        print(f"Math Accuracy Score: {r['math_score']}%")
        print(f"Formatting Score: {r['formatting_score']}%")
        print()
        print(f"Overall Score: {r['overall_score']}%")
        print()
        print(f"Status: {r['status']}")
        print()
        print("Detected Issues:")
        print("-" * 40)
        
        # Grammar issues
        grammar_errors = r['grammar_result'].get('errors', [])
        if grammar_errors:
            print("[Grammar]")
            for error in grammar_errors[:5]:  # Show first 5
                print(f"- {error.get('original', 'Unknown')}: {error.get('suggestion', 'No suggestion')}")
            if len(grammar_errors) > 5:
                print(f"  ... and {len(grammar_errors) - 5} more")
            print()
        
        # Formatting issues
        formatting_errors = r['formatting_result'].get('issues', [])
        if formatting_errors:
            print("[Formatting]")
            for error in formatting_errors[:5]:  # Show first 5
                print(f"- {error.get('description', 'Unknown issue')}")
            if len(formatting_errors) > 5:
                print(f"  ... and {len(formatting_errors) - 5} more")
            print()
        
        # Math issues
        math_errors = r['math_result'].get('errors', [])
        if math_errors:
            print("[Math]")
            for error in math_errors[:5]:  # Show first 5
                print(f"- {error.get('expression', 'Unknown')}: Expected {error.get('expected_result', 'N/A')}")
            if len(math_errors) > 5:
                print(f"  ... and {len(math_errors) - 5} more")
            print()
        
        if not grammar_errors and not formatting_errors and not math_errors:
            print("No significant issues detected!")
        
        print(f"{'='*50}\n")
    
    def save_json_report(self, output_dir: str = "reports"):
        """Save analysis results as JSON."""
        if not self.analysis_results:
            return None
        
        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Generate filename
        base_name = Path(self.pdf_name).stem
        json_filename = f"{base_name}_report.json"
        json_path = output_path / json_filename
        
        # Save JSON
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(self.analysis_results, f, indent=2, ensure_ascii=False)
        
        print(f"JSON report saved to: {json_path}")
        return str(json_path)
    
    def generate_corrected_pdf(self, output_dir: str = "corrected"):
        """Generate a corrected PDF with annotations."""
        if not self.analysis_results:
            return None
        
        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Generate filename
        base_name = Path(self.pdf_name).stem
        corrected_filename = f"{base_name}_corrected.pdf"
        corrected_path = output_path / corrected_filename
        
        try:
            # Open original PDF
            doc = fitz.open(self.pdf_path)
            
            # Add summary page at the beginning
            summary_page = doc.new_page()
            
            # Add summary text
            summary_text = f"""
PDF ANALYSIS SUMMARY
===================

File: {self.analysis_results['file_name']}
Pages: {self.analysis_results['page_count']}
Overall Score: {self.analysis_results['overall_score']}%
Status: {self.analysis_results['status']}

Scores:
- Grammar: {self.analysis_results['grammar_score']}%
- Spelling: {self.analysis_results['spelling_score']}%
- Math: {self.analysis_results['math_score']}%
- Formatting: {self.analysis_results['formatting_score']}%

Detected Languages: {', '.join(self.analysis_results['detected_languages'])}
Document Type: {self.analysis_results['document_type']}

Issues Found:
"""
            
            # Add issue summaries
            grammar_errors = self.analysis_results['grammar_result'].get('errors', [])
            if grammar_errors:
                summary_text += f"\nGrammar/Spelling ({len(grammar_errors)} issues):\n"
                for error in grammar_errors[:10]:
                    summary_text += f"  - {error.get('original', 'Unknown')}: {error.get('suggestion', 'No suggestion')}\n"
            
            formatting_errors = self.analysis_results['formatting_result'].get('issues', [])
            if formatting_errors:
                summary_text += f"\nFormatting ({len(formatting_errors)} issues):\n"
                for error in formatting_errors[:10]:
                    summary_text += f"  - {error.get('description', 'Unknown issue')}\n"
            
            math_errors = self.analysis_results['math_result'].get('errors', [])
            if math_errors:
                summary_text += f"\nMathematical ({len(math_errors)} issues):\n"
                for error in math_errors[:10]:
                    summary_text += f"  - {error.get('expression', 'Unknown')}: Expected {error.get('expected_result', 'N/A')}\n"
            
            # Add text to summary page
            summary_page.insert_text(
                fitz.Point(50, 50),
                summary_text,
                fontsize=10,
                fontname="helvetica"
            )
            
            # Save corrected PDF
            doc.save(str(corrected_path))
            doc.close()
            
            print(f"Corrected PDF saved to: {corrected_path}")
            return str(corrected_path)
            
        except Exception as e:
            print(f"Error generating corrected PDF: {e}")
            return None


async def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Analyze PDF files for grammar, spelling, formatting, and mathematical errors"
    )
    parser.add_argument(
        "file",
        help="Path to PDF file to analyze"
    )
    parser.add_argument(
        "--output-dir",
        default="reports",
        help="Directory to save reports (default: reports)"
    )
    parser.add_argument(
        "--corrected-dir",
        default="corrected",
        help="Directory to save corrected PDFs (default: corrected)"
    )
    parser.add_argument(
        "--no-json",
        action="store_true",
        help="Skip JSON report generation"
    )
    parser.add_argument(
        "--no-corrected",
        action="store_true",
        help="Skip corrected PDF generation"
    )
    
    args = parser.parse_args()
    
    # Check if file exists
    if not os.path.exists(args.file):
        print(f"Error: File not found: {args.file}")
        sys.exit(1)
    
    # Check if file is PDF
    if not args.file.lower().endswith('.pdf'):
        print(f"Error: File is not a PDF: {args.file}")
        sys.exit(1)
    
    try:
        # Create analyzer
        analyzer = PDFAnalyzer(args.file)
        
        # Run analysis
        results = await analyzer.analyze()
        
        if not results:
            print("Analysis failed")
            sys.exit(1)
        
        # Print report
        analyzer.print_report()
        
        # Save JSON report
        if not args.no_json:
            analyzer.save_json_report(args.output_dir)
        
        # Generate corrected PDF
        if not args.no_corrected:
            analyzer.generate_corrected_pdf(args.corrected_dir)
        
        print("Analysis complete!")
        
    except Exception as e:
        print(f"Error during analysis: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
