#!/usr/bin/env python3
"""
Create sample PDF files for testing the PDF analysis CLI.
"""

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas


def create_sample_english_pdf(filename="sample_english.pdf"):
    """Create a sample English PDF with some errors for testing."""
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Add title
    title = Paragraph("Technical Report Sample", styles['Title'])
    story.append(title)
    story.append(Spacer(1, 0.2*inch))
    
    # Add content with intentional errors
    content = """
    This is a sample technical report for testing PDF analysis.
    
    The report contains several intentional errors:
    
    1. Spelling: "recieve" instead of "receive"
    2. Grammar: "Their is" instead of "There is"
    3. Math: 333 + 5666 = 99999 (incorrect, should be 5999)
    4. Formatting: Inconsistent spacing
    
    The objective of this document is to test the PDF analysis system.
    We want to ensure that the system can detect grammar mistakes,
    spelling errors, and mathematical inaccuracies.
    
    Mathematical calculations:
    - 100 + 200 = 300 (correct)
    - 50 * 3 = 150 (correct)
    - 1000 / 10 = 100 (correct)
    - 25 + 75 = 200 (incorrect, should be 100)
    
    The system should identify these issues and provide suggestions
    for correction.
    """
    
    para = Paragraph(content, styles['Normal'])
    story.append(para)
    
    doc.build(story)
    print(f"Created sample English PDF: {filename}")


def create_sample_math_pdf(filename="sample_math.pdf"):
    """Create a sample PDF with mathematical content."""
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Add title
    title = Paragraph("Mathematical Analysis Report", styles['Title'])
    story.append(title)
    story.append(Spacer(1, 0.2*inch))
    
    # Add mathematical content
    content = """
    Mathematical Calculations and Analysis
    
    This document contains various mathematical expressions
    for testing the mathematical validation system.
    
    Basic Arithmetic:
    - 10 + 20 = 30
    - 50 - 15 = 35
    - 8 * 7 = 56
    - 100 / 4 = 25
    
    Complex Calculations:
    - 333 + 5666 = 99999 (This is incorrect)
    - 150 * 4 = 600
    - 1000 / 25 = 40
    - 75 + 25 = 200 (This is incorrect, should be 100)
    
    The analysis system should detect the incorrect calculations
    and provide the correct results.
    """
    
    para = Paragraph(content, styles['Normal'])
    story.append(para)
    
    doc.build(story)
    print(f"Created sample math PDF: {filename}")


def create_sample_bengali_pdf(filename="sample_bengali.pdf"):
    """Create a sample Bengali PDF for testing."""
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Add title
    title = Paragraph("বাংলা নমুনা নথি", styles['Title'])
    story.append(title)
    story.append(Spacer(1, 0.2*inch))
    
    # Add Bengali content
    content = """
    এটি বাংলা নমুনা নথি পরীক্ষার জন্য।
    
    এই নথিতে কিছু বাংলা টেক্সট রয়েছে।
    আমরা এটি ব্যবহার করব ভাষা সনাক্তকরণ
    এবং বিশ্লেষণ পরীক্ষা করার জন্য।
    
    বাংলা ভাষা একটি গুরুত্বপূর্ণ ভাষা।
    এটি বাংলাদেশ এবং ভারতের পশ্চিমবঙ্গে কথিত হয়।
    """
    
    para = Paragraph(content, styles['Normal'])
    story.append(para)
    
    doc.build(story)
    print(f"Created sample Bengali PDF: {filename}")


if __name__ == "__main__":
    print("Creating sample PDF files for testing...")
    
    # Check if reportlab is installed
    try:
        import reportlab
    except ImportError:
        print("Installing reportlab...")
        import subprocess
        subprocess.check_call(["pip", "install", "reportlab"])
    
    create_sample_english_pdf()
    create_sample_math_pdf()
    create_sample_bengali_pdf()
    
    print("\nAll sample PDFs created successfully!")
