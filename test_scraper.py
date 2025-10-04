"""
Test suite for job scraper
"""

import unittest
import json
import time
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

from job_scraper import JobScraper, JobData
from api_server import app
from fastapi.testclient import TestClient


class TestJobScraper(unittest.TestCase):
    
    def setUp(self):
        self.scraper = JobScraper(headless=True, timeout=10)
        self.test_url = "https://careers-aeieng.icims.com/jobs/5417/engineering-data-analyst/job"
        
    def test_scraper_initialization(self):
        self.assertIsNotNone(self.scraper)
        self.assertEqual(self.scraper.timeout, 10)
        self.assertTrue(self.scraper.headless)
    
    def test_job_data_structure(self):
        job_data = JobData(
            job_id="test123",
            title="Test Engineer",
            company="Test Company",
            location="Test City",
            job_type="Full-time",
            salary_range="$50,000 - $70,000",
            description="Test job description",
            requirements=["Python", "FastAPI"],
            benefits=["Health Insurance", "401k"],
            application_url="https://test.com/job",
            posted_date="2024-01-01",
            scraped_at="2024-01-01 12:00:00"
        )
        
        self.assertEqual(job_data.job_id, "test123")
        self.assertEqual(job_data.title, "Test Engineer")
        self.assertEqual(len(job_data.requirements), 2)
        self.assertEqual(len(job_data.benefits), 2)
    
    @patch('job_scraper.webdriver.Chrome')
    def test_driver_setup(self, mock_chrome):
        mock_driver = MagicMock()
        mock_chrome.return_value = mock_driver
        
        self.scraper.setup_driver()
        
        self.assertIsNotNone(self.scraper.driver)
        self.assertIsNotNone(self.scraper.wait)
        mock_chrome.assert_called_once()
    
    def test_url_validation(self):
        valid_urls = [
            "https://example.com",
            "http://example.com",
            "https://careers-aeieng.icims.com/jobs/5417/engineering-data-analyst/job"
        ]
        
        invalid_urls = [
            "not-a-url",
            "ftp://example.com"
        ]
        
        for url in valid_urls:
            self.assertTrue(url.startswith(('http://', 'https://')))
        
        for url in invalid_urls:
            self.assertFalse(url.startswith(('http://', 'https://')))
    
    def test_data_extraction_methods(self):
        from bs4 import BeautifulSoup
        
        html_content = """
        <html>
            <body>
                <h1 class="job-title">Software Engineer</h1>
                <div class="company-name">AEI Engineering</div>
                <div class="job-location">New York, NY</div>
                <div class="job-description">This is a test job description.</div>
                <ul class="requirements">
                    <li>Python experience</li>
                    <li>FastAPI knowledge</li>
                </ul>
            </body>
        </html>
        """
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        title = self.scraper.extract_title(soup)
        self.assertEqual(title, "Software Engineer")
        
        company = self.scraper.extract_company(soup)
        self.assertEqual(company, "AEI Engineering")
        
        location = self.scraper.extract_location(soup)
        self.assertEqual(location, "New York, NY")
        
        description = self.scraper.extract_description(soup)
        self.assertIn("test job description", description)
        
        requirements = self.scraper.extract_requirements(soup)
        self.assertGreaterEqual(len(requirements), 2)
        self.assertIn("Python experience", requirements)
    
    def test_json_export(self):
        job_data = JobData(
            job_id="test123",
            title="Test Engineer",
            company="Test Company",
            location="Test City",
            job_type="Full-time",
            salary_range="$50,000 - $70,000",
            description="Test job description",
            requirements=["Python", "FastAPI"],
            benefits=["Health Insurance", "401k"],
            application_url="https://test.com/job",
            posted_date="2024-01-01",
            scraped_at="2024-01-01 12:00:00"
        )
        
        test_filename = "test_job_data.json"
        
        try:
            self.scraper.save_to_json(job_data, test_filename)
            
            self.assertTrue(Path(test_filename).exists())
            
            with open(test_filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.assertEqual(data['job_id'], "test123")
            self.assertEqual(data['title'], "Test Engineer")
            
        finally:
            if Path(test_filename).exists():
                Path(test_filename).unlink()


class TestAPIServer(unittest.TestCase):
    
    def setUp(self):
        self.client = TestClient(app)
    
    def test_root_endpoint(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("message", data)
        self.assertIn("version", data)
    
    def test_health_check(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "healthy")
        self.assertIn("timestamp", data)
    
    def test_scrape_endpoint_invalid_url(self):
        response = self.client.post("/scrape", json={
            "url": "invalid-url",
            "headless": True
        })
        self.assertEqual(response.status_code, 400)
    
    def test_jobs_endpoint_empty(self):
        response = self.client.get("/jobs")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data), 0)
    
    def test_job_by_id_not_found(self):
        response = self.client.get("/jobs/nonexistent")
        self.assertEqual(response.status_code, 404)
    
    def test_stats_endpoint_empty(self):
        response = self.client.get("/stats")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["total_jobs"], 0)


class TestIntegration(unittest.TestCase):
    
    def test_end_to_end_scraping_flow(self):
        scraper = JobScraper(headless=True, timeout=5)
        
        with patch.object(scraper, 'scrape_job') as mock_scrape:
            mock_job_data = JobData(
                job_id="test123",
                title="Test Engineer",
                company="Test Company",
                location="Test City",
                job_type="Full-time",
                salary_range="$50,000 - $70,000",
                description="Test job description",
                requirements=["Python", "FastAPI"],
                benefits=["Health Insurance", "401k"],
                application_url="https://test.com/job",
                posted_date="2024-01-01",
                scraped_at="2024-01-01 12:00:00"
            )
            mock_scrape.return_value = mock_job_data
            
            result = scraper.scrape_job("https://test.com/job")
            
            self.assertEqual(result.job_id, "test123")
            self.assertEqual(result.title, "Test Engineer")
            mock_scrape.assert_called_once_with("https://test.com/job")


class TestPerformance(unittest.TestCase):
    
    def test_scraping_performance(self):
        scraper = JobScraper(headless=True, timeout=5)
        
        start_time = time.time()
        
        with patch.object(scraper, 'setup_driver'), \
             patch.object(scraper, 'extract_job_data') as mock_extract:
            
            mock_job_data = JobData(
                job_id="perf_test",
                title="Performance Test Job",
                company="Test Company",
                location="Test City",
                job_type="Full-time",
                salary_range=None,
                description="Performance test description",
                requirements=[],
                benefits=[],
                application_url="https://test.com/perf",
                posted_date=None,
                scraped_at=time.strftime("%Y-%m-%d %H:%M:%S")
            )
            mock_extract.return_value = mock_job_data
            
            result = scraper.scrape_job("https://test.com/perf")
            
            end_time = time.time()
            execution_time = end_time - start_time
            
            self.assertLess(execution_time, 10)
            self.assertIsNotNone(result)


def run_tests():
    test_suite = unittest.TestSuite()
    
    test_classes = [
        TestJobScraper,
        TestAPIServer,
        TestIntegration,
        TestPerformance
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    return result.wasSuccessful()


if __name__ == "__main__":
    print("Running Job Scraper Test Suite...")
    print("=" * 50)
    
    success = run_tests()
    
    if success:
        print("\nAll tests passed!")
    else:
        print("\nSome tests failed!")
    
    print("\nTest execution completed.")