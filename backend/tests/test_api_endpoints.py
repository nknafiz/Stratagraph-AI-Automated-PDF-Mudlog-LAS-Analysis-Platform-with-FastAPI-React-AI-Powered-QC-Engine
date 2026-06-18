"""
Test script for QC engine API endpoints.
This script tests the enhanced backend with:
- PDF extraction with coordinates
- Category-wise scoring
- AI recommendations
- PDF annotation with red markers
"""

import requests
import json
import os
from typing import Dict, Any
from datetime import datetime


class QCAPITester:
    """Test class for QC engine API endpoints."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.auth_token = None
        self.report_id = None
        
    def login(self, username: str = "admin@stratagraph.com", password: str = "admin123") -> bool:
        """Login and get auth token."""
        try:
            response = requests.post(
                f"{self.base_url}/api/v1/auth/login",
                json={"email": username, "password": password}
            )
            if response.status_code == 200:
                data = response.json()
                self.auth_token = data.get("access_token")
                print(f"✓ Login successful")
                return True
            else:
                print(f"✗ Login failed: {response.status_code}")
                print(f"  Response: {response.text}")
                return False
        except Exception as e:
            print(f"✗ Login error: {e}")
            return False
    
    def upload_pdf(self, pdf_path: str, file_type: str = "general_pdf") -> Dict[str, Any]:
        """Upload a PDF file for analysis."""
        try:
            rid = self.report_id
            if not rid:
                print("✗ No report ID available for upload")
                return {}
            
            if not os.path.exists(pdf_path):
                print(f"✗ PDF file not found: {pdf_path}")
                return {}
            
            with open(pdf_path, 'rb') as f:
                files = {'file': (os.path.basename(pdf_path), f, 'application/pdf')}
                data = {'file_type': file_type}
                
                headers = {}
                if self.auth_token:
                    headers['Authorization'] = f'Bearer {self.auth_token}'
                
                response = requests.post(
                    f"{self.base_url}/api/v1/reports/{rid}/upload",
                    files=files,
                    data=data,
                    headers=headers
                )
                
                if response.status_code == 201:
                    result = response.json()
                    print(f"✓ PDF uploaded successfully")
                    return result
                else:
                    print(f"✗ Upload failed: {response.status_code}")
                    print(f"  Response: {response.text}")
                    return {}
        except Exception as e:
            print(f"✗ Upload error: {e}")
            return {}
    
    def create_report(self, job_name: str = "Test QC Analysis") -> Dict[str, Any]:
        """Create a new QC report."""
        try:
            headers = {}
            if self.auth_token:
                headers['Authorization'] = f'Bearer {self.auth_token}'
            
            response = requests.post(
                f"{self.base_url}/api/v1/reports/",
                json={"job_name": job_name},
                headers=headers
            )
            
            if response.status_code == 201:
                result = response.json()
                self.report_id = result.get("id")
                print(f"✓ Report created: {self.report_id}")
                return result
            else:
                print(f"✗ Report creation failed: {response.status_code}")
                print(f"  Response: {response.text}")
                return {}
        except Exception as e:
            print(f"✗ Report creation error: {e}")
            return {}
    
    def run_qc(self, report_id: str = None) -> Dict[str, Any]:
        """Run QC analysis on a report."""
        try:
            rid = report_id or self.report_id
            if not rid:
                print("✗ No report ID available")
                return {}
            
            headers = {}
            if self.auth_token:
                headers['Authorization'] = f'Bearer {self.auth_token}'
            
            response = requests.post(
                f"{self.base_url}/api/v1/reports/{rid}/run",
                headers=headers
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✓ QC analysis started")
                return result
            else:
                print(f"✗ QC run failed: {response.status_code}")
                print(f"  Response: {response.text}")
                return {}
        except Exception as e:
            print(f"✗ QC run error: {e}")
            return {}
    
    def get_qc_status(self, report_id: str = None) -> Dict[str, Any]:
        """Get QC analysis status."""
        try:
            rid = report_id or self.report_id
            if not rid:
                print("✗ No report ID available")
                return {}
            
            headers = {}
            if self.auth_token:
                headers['Authorization'] = f'Bearer {self.auth_token}'
            
            response = requests.get(
                f"{self.base_url}/api/v1/reports/{rid}/status",
                headers=headers
            )
            
            if response.status_code == 200:
                result = response.json()
                return result
            else:
                print(f"✗ Status check failed: {response.status_code}")
                return {}
        except Exception as e:
            print(f"✗ Status check error: {e}")
            return {}
    
    def get_qc_detail(self, report_id: str = None) -> Dict[str, Any]:
        """Get detailed QC report with category scores and recommendations."""
        try:
            rid = report_id or self.report_id
            if not rid:
                print("✗ No report ID available")
                return {}
            
            headers = {}
            if self.auth_token:
                headers['Authorization'] = f'Bearer {self.auth_token}'
            
            response = requests.get(
                f"{self.base_url}/api/v1/reports/{rid}/detail",
                headers=headers
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✓ Detailed report retrieved")
                return result
            else:
                print(f"✗ Detail retrieval failed: {response.status_code}")
                print(f"  Response: {response.text}")
                return {}
        except Exception as e:
            print(f"✗ Detail retrieval error: {e}")
            return {}
    
    def generate_annotated_pdf(self, report_id: str = None, output_path: str = "annotated.pdf") -> bool:
        """Generate annotated PDF with error markers."""
        try:
            rid = report_id or self.report_id
            if not rid:
                print("✗ No report ID available")
                return False
            
            headers = {}
            if self.auth_token:
                headers['Authorization'] = f'Bearer {self.auth_token}'
            
            response = requests.post(
                f"{self.base_url}/api/v1/reports/{rid}/generate-corrected-pdf",
                headers=headers,
                stream=True
            )
            
            if response.status_code == 200:
                with open(output_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                print(f"✓ Annotated PDF generated: {output_path}")
                return True
            else:
                print(f"✗ PDF generation failed: {response.status_code}")
                print(f"  Response: {response.text}")
                return False
        except Exception as e:
            print(f"✗ PDF generation error: {e}")
            return False
    
    def wait_for_completion(self, report_id: str = None, timeout: int = 300) -> bool:
        """Wait for QC analysis to complete."""
        import time
        
        rid = report_id or self.report_id
        if not rid:
            print("✗ No report ID available")
            return False
        
        print(f"Waiting for QC analysis to complete (timeout: {timeout}s)...")
        start_time = datetime.now()
        
        while True:
            status = self.get_qc_status(rid)
            
            if not status:
                return False
            
            status_value = status.get("status")
            progress = status.get("progress", 0)
            
            if status_value == "complete":
                print(f"✓ QC analysis completed")
                return True
            elif status_value == "failed":
                print(f"✗ QC analysis failed")
                return False
            
            elapsed = (datetime.now() - start_time).total_seconds()
            if elapsed > timeout:
                print(f"✗ Timeout waiting for completion")
                return False
            
            print(f"  Status: {status_value}, Progress: {progress:.1f}%")
            time.sleep(5)
    
    def display_results(self, detail: Dict[str, Any]):
        """Display detailed QC results."""
        print("\n" + "="*60)
        print("QC ANALYSIS RESULTS")
        print("="*60)
        
        print(f"\nOverall Score: {detail.get('score', 0):.2f}/100")
        print(f"Verdict: {detail.get('verdict', 'N/A')}")
        print(f"Total Checks: {detail.get('total_checks', 0)}")
        print(f"Passed: {detail.get('passed_checks', 0)}")
        print(f"Failed: {detail.get('failed_checks', 0)}")
        print(f"Review: {detail.get('review_checks', 0)}")
        
        print("\n" + "-"*60)
        print("CATEGORY SCORES")
        print("-"*60)
        
        category_scores = detail.get('category_scores', {})
        for category, score_data in category_scores.items():
            print(f"\n{category.upper()}:")
            print(f"  Score: {score_data.get('score', 0):.2f}/100")
            print(f"  Total: {score_data.get('total_checks', 0)}")
            print(f"  Passed: {score_data.get('passed_checks', 0)}")
            print(f"  Failed: {score_data.get('failed_checks', 0)}")
            print(f"  Review: {score_data.get('review_checks', 0)}")
            print(f"  Errors: {len(score_data.get('errors', []))}")
        
        print("\n" + "-"*60)
        print("AI RECOMMENDATIONS")
        print("-"*60)
        
        recommendations = detail.get('recommendations', [])
        for i, rec in enumerate(recommendations, 1):
            print(f"\n{i}. {rec.get('category', 'N/A')} ({rec.get('severity', 'N/A')})")
            print(f"   Priority: {rec.get('priority', 0)}")
            print(f"   Score: {rec.get('score', 0):.2f}")
            print(f"   Message: {rec.get('message', 'N/A')}")
            print(f"   Error Count: {rec.get('error_count', 0)}")
            print(f"   Suggested Actions:")
            for action in rec.get('suggested_actions', []):
                print(f"     - {action}")
        
        print("\n" + "="*60)
    
    def run_full_test(self, pdf_path: str, file_type: str = "general_pdf"):
        """Run complete test workflow."""
        print("\n" + "="*60)
        print("STARTING FULL QC API TEST")
        print("="*60)
        
        # Step 1: Login
        if not self.login():
            print("\n✗ Login failed. Check credentials: admin@stratagraph.com / admin123")
            return False
        
        # Step 2: Create report FIRST (before upload)
        if not self.create_report(f"Test QC - {os.path.basename(pdf_path)}"):
            return False
        
        # Step 3: Upload PDF (now with report_id)
        upload_result = self.upload_pdf(pdf_path, file_type)
        if not upload_result:
            return False
        
        # Step 4: Run QC
        if not self.run_qc():
            return False
        
        # Step 5: Wait for completion
        if not self.wait_for_completion():
            return False
        
        # Step 6: Get detailed results
        detail = self.get_qc_detail()
        if not detail:
            return False
        
        # Step 7: Display results
        self.display_results(detail)
        
        # Step 8: Generate annotated PDF
        output_dir = os.path.dirname(pdf_path)
        output_path = os.path.join(output_dir, "annotated_" + os.path.basename(pdf_path))
        self.generate_annotated_pdf(output_path=output_path)
        
        print("\n✓ Full test completed successfully!")
        return True


def main():
    """Main test function."""
    import sys
    
    base_url = "http://localhost:8000"
    if len(sys.argv) > 1:
        base_url = sys.argv[1]
    
    tester = QCAPITester(base_url)
    
    # Test with error PDF
    test_pdf = "/Users/nk.nafizkhan/pdf-analysic/backend/tests/test_pdfs/test_with_errors.pdf"
    
    if os.path.exists(test_pdf):
        print(f"\nTesting with: {test_pdf}")
        tester.run_full_test(test_pdf, "general_pdf")
    else:
        print(f"Test PDF not found: {test_pdf}")
        print("Please run create_test_pdfs.py first to generate test PDFs.")


if __name__ == "__main__":
    main()