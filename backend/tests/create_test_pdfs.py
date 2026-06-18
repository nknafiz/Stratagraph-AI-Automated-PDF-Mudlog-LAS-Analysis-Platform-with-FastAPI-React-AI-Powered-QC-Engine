"""
Script to create test PDFs with various error types for testing the QC engine.
"""
import fitz  # PyMuPDF
from datetime import datetime
import os


def create_test_pdf_with_errors(output_path: str):
    """
    Create a test PDF with various error types:
    - Spelling errors
    - Grammar errors
    - Mathematical errors
    - Formatting issues
    """
    doc = fitz.open()
    
    # Page 1: Spelling and Grammar Errors
    page1 = doc.new_page(width=612, height=792)  # Letter size
    
    text = """
TEST DOCUMENT FOR PDF ANALYSIS
==============================

This document contains varios types of errors for testing the QC engine.

SPELLING ERRORS:
----------------
The quik brown fox jumps over the lazy dog.
I recieve the package yesterday.
The accomodation was very confortable.
She definitly wants to go to the party.
The occurence was unexpected.

GRAMMAR ERRORS:
---------------
He don't know the answer.
She have a beautiful house.
They was going to the store.
I has many books.
The team are playing well.

MATHEMATICAL ERRORS:
--------------------
2 + 2 = 5
10 - 3 = 8
5 * 6 = 25
100 / 4 = 30
15 + 25 = 50

FORMATTING ISSUES:
------------------
Date formats: 2024-01-15, 01/15/2024, 15-01-2024
Number formats: 1,000.50, 1.000,50, 1 000.50
Inconsistent spacing:  This  has  multiple  spaces.
"""
    
    page1.insert_text(
        fitz.Point(50, 50),
        text,
        fontsize=11,
        fontname="helvetica"
    )
    
    # Page 2: More formatting and technical errors
    page2 = doc.new_page(width=612, height=792)
    
    text2 = """
PAGE 2: ADDITIONAL ERRORS
==========================

CAPITALIZATION ISSUES:
----------------------
THIS IS ALL CAPS TEXT.
this is all lowercase text.
Mixed Capitalization In Sentences.

PUNCTUATION ISSUES:
-------------------
Missing punctuation at end of sentences
Double punctuation marks..
Spaces before punctuation marks .
Missing spaces after punctuation.Words run together.

TECHNICAL CONTENT:
------------------
Well Information:
API: 12-345-67890
UWI: 12-34-567-8901-00
Operator: Example Oil Company
Field: Test Field
Country: United States

Drilling Parameters:
Depth: 10,000 ft
Mud Weight: 12.5 ppg
ROP: 50 ft/hr
WOB: 20,000 lbs
RPM: 120

CALCULATION ERRORS:
-------------------
Total Depth: 8,500 + 1,500 = 9,500 (should be 10,000)
Mud Volume: 500 + 300 = 900 (should be 800)
Circulation Time: 45 + 30 = 85 (should be 75)
"""
    
    page2.insert_text(
        fitz.Point(50, 50),
        text2,
        fontsize=11,
        fontname="helvetica"
    )
    
    # Page 3: Table formatting and consistency issues
    page3 = doc.new_page(width=612, height=792)
    
    text3 = """
PAGE 3: TABLE AND STRUCTURE ISSUES
===================================

TABLE FORMATTING:
-----------------
Parameter      Value     Unit
Depth          10000     ft
Temperature    250       F
Pressure       5000      psi
Flow Rate      500       bbl/day

Note: Inconsistent alignment in table above.

HEADER/FOOTER INCONSISTENCY:
----------------------------
This page has different header formatting compared to page 1.
The footer information is also inconsistent.

MISSING INFORMATION:
---------------------
[Missing well name]
[Missing completion date]
[Missing operator contact]

DUPLICATE INFORMATION:
----------------------
The well API number is 12-345-67890.
The well API number is 12-345-67890. (duplicate)
"""
    
    page3.insert_text(
        fitz.Point(50, 50),
        text3,
        fontsize=11,
        fontname="helvetica"
    )
    
    # Save the document
    doc.save(output_path)
    doc.close()
    
    print(f"Test PDF created at: {output_path}")


def create_clean_test_pdf(output_path: str):
    """
    Create a clean test PDF without errors for baseline testing.
    """
    doc = fitz.open()
    
    page = doc.new_page(width=612, height=792)
    
    text = """
CLEAN TEST DOCUMENT
===================

This document contains no errors and should pass all QC checks.

SPELLING:
----------
The quick brown fox jumps over the lazy dog.
I received the package yesterday.
The accommodation was very comfortable.
She definitely wants to go to the party.
The occurrence was unexpected.

GRAMMAR:
--------
He doesn't know the answer.
She has a beautiful house.
They were going to the store.
I have many books.
The team is playing well.

MATHEMATICS:
------------
2 + 2 = 4
10 - 3 = 7
5 * 6 = 30
100 / 4 = 25
15 + 25 = 40

FORMATTING:
-----------
Date format: 2024-01-15
Number format: 1,000.50
Consistent spacing throughout.
"""
    
    page.insert_text(
        fitz.Point(50, 50),
        text,
        fontsize=11,
        fontname="helvetica"
    )
    
    doc.save(output_path)
    doc.close()
    
    print(f"Clean test PDF created at: {output_path}")


def create_large_test_pdf(output_path: str, num_pages: int = 10):
    """
    Create a large test PDF with multiple pages for performance testing.
    """
    doc = fitz.open()
    
    for i in range(num_pages):
        page = doc.new_page(width=612, height=792)
        
        text = f"""
PAGE {i + 1} OF {num_pages}
========================

This is page {i + 1} of a {num_pages}-page document for testing
performance with large PDF files.

CONTENT ON PAGE {i + 1}:
-------------------------
Sample text for analysis.
The quick brown fox jumps over the lazy dog.
Mathematical expression: {i + 1} + {i + 2} = {2 * i + 3}
Date: 2024-01-{(i % 30) + 1:02d}
Number: {i * 1000:,.2f}

Additional content to fill the page and test processing performance.
This text should be analyzed for grammar, spelling, and formatting.
The system should handle multi-page documents efficiently.

Page {i + 1} content ends here.
"""
        
        page.insert_text(
            fitz.Point(50, 50),
            text,
            fontsize=11,
            fontname="helvetica"
        )
    
    doc.save(output_path)
    doc.close()
    
    print(f"Large test PDF ({num_pages} pages) created at: {output_path}")


if __name__ == "__main__":
    # Create test directory if it doesn't exist
    test_dir = "/Users/nk.nafizkhan/pdf-analysic/backend/tests/test_pdfs"
    os.makedirs(test_dir, exist_ok=True)
    
    # Create test PDFs
    print("Creating test PDFs...")
    
    create_test_pdf_with_errors(os.path.join(test_dir, "test_with_errors.pdf"))
    create_clean_test_pdf(os.path.join(test_dir, "test_clean.pdf"))
    create_large_test_pdf(os.path.join(test_dir, "test_large_10pages.pdf"), num_pages=10)
    create_large_test_pdf(os.path.join(test_dir, "test_large_50pages.pdf"), num_pages=50)
    
    print("\nAll test PDFs created successfully!")
    print(f"Test PDFs location: {test_dir}")
