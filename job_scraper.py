"""
Web scraper for job postings
"""

import time
import json
import logging
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


@dataclass
class JobData:
    job_id: str
    title: str
    company: str
    location: str
    job_type: Optional[str]
    salary_range: Optional[str]
    description: str
    requirements: List[str]
    benefits: List[str]
    application_url: str
    posted_date: Optional[str]
    scraped_at: str


class JobScraper:
    def __init__(self, headless=True, timeout=30):
        self.headless = headless
        self.timeout = timeout
        self.driver = None
        self.wait = None
        
    def setup_driver(self):
        try:
            chrome_options = Options()
            
            if self.headless:
                chrome_options.add_argument("--headless")
            
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--window-size=1920,1080")
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.wait = WebDriverWait(self.driver, self.timeout)
            
            logger.info("WebDriver initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize WebDriver: {str(e)}")
            raise
    
    def handle_cookies(self):
        try:
            time.sleep(3)
            
            cookie_selectors = [
                "button[id*='cookie']",
                "button[class*='cookie']",
                "button[class*='accept']",
                ".cookie-banner button",
                "#cookie-accept"
            ]
            
            for selector in cookie_selectors:
                try:
                    cookie_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if cookie_button.is_displayed():
                        cookie_button.click()
                        logger.info("Cookie consent accepted")
                        time.sleep(2)
                        break
                except NoSuchElementException:
                    continue
                    
        except Exception as e:
            logger.warning(f"Cookie handling failed: {str(e)}")
    
    def extract_job_data(self, url):
        try:
            logger.info(f"Scraping job data from: {url}")
            
            self.driver.get(url)
            self.handle_cookies()
            
            self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            time.sleep(3)
            
            page_source = self.driver.page_source
            soup = BeautifulSoup(page_source, 'html.parser')
            
            job_id = url.split('/')[-2] if '/' in url else "unknown"
            
            title = self.extract_title(soup)
            company = self.extract_company(soup)
            location = self.extract_location(soup)
            job_type = self.extract_job_type(soup)
            salary_range = self.extract_salary(soup)
            description = self.extract_description(soup)
            requirements = self.extract_requirements(soup)
            benefits = self.extract_benefits(soup)
            posted_date = self.extract_posted_date(soup)
            
            job_data = JobData(
                job_id=job_id,
                title=title,
                company=company,
                location=location,
                job_type=job_type,
                salary_range=salary_range,
                description=description,
                requirements=requirements,
                benefits=benefits,
                application_url=url,
                posted_date=posted_date,
                scraped_at=time.strftime("%Y-%m-%d %H:%M:%S")
            )
            
            logger.info(f"Successfully extracted data for job: {title}")
            return job_data
            
        except Exception as e:
            logger.error(f"Failed to extract job data: {str(e)}")
            raise
    
    def extract_title(self, soup):
        selectors = [
            "h1.job-title",
            "h1[class*='title']",
            ".job-header h1",
            "h1",
            ".job-title"
        ]
        
        for selector in selectors:
            try:
                element = soup.select_one(selector)
                if element and element.get_text(strip=True):
                    return element.get_text(strip=True)
            except:
                continue
        
        return "Job Title Not Found"
    
    def extract_company(self, soup):
        selectors = [
            ".company-name",
            "[class*='company']",
            ".job-company",
            ".employer-name"
        ]
        
        for selector in selectors:
            try:
                element = soup.select_one(selector)
                if element and element.get_text(strip=True):
                    return element.get_text(strip=True)
            except:
                continue
        
        return "AEI Engineering"
    
    def extract_location(self, soup):
        selectors = [
            ".job-location",
            "[class*='location']",
            ".location",
            ".job-address"
        ]
        
        for selector in selectors:
            try:
                element = soup.select_one(selector)
                if element and element.get_text(strip=True):
                    return element.get_text(strip=True)
            except:
                continue
        
        return "Location Not Specified"
    
    def extract_job_type(self, soup):
        selectors = [
            ".job-type",
            "[class*='type']",
            ".employment-type"
        ]
        
        for selector in selectors:
            try:
                element = soup.select_one(selector)
                if element and element.get_text(strip=True):
                    return element.get_text(strip=True)
            except:
                continue
        
        return None
    
    def extract_salary(self, soup):
        selectors = [
            ".salary",
            "[class*='salary']",
            ".compensation",
            ".pay-range"
        ]
        
        for selector in selectors:
            try:
                element = soup.select_one(selector)
                if element and element.get_text(strip=True):
                    return element.get_text(strip=True)
            except:
                continue
        
        return None
    
    def extract_description(self, soup):
        selectors = [
            ".job-description",
            "[class*='description']",
            ".job-content",
            ".job-details",
            ".description"
        ]
        
        for selector in selectors:
            try:
                element = soup.select_one(selector)
                if element:
                    text = element.get_text(separator='\n', strip=True)
                    if text and len(text) > 50:
                        return text
            except:
                continue
        
        try:
            body = soup.find('body')
            if body:
                return body.get_text(separator='\n', strip=True)[:2000]
        except:
            pass
        
        return "Description not found"
    
    def extract_requirements(self, soup):
        requirements = []
        
        req_selectors = [
            ".requirements",
            "[class*='requirement']",
            ".qualifications",
            ".skills",
            ".responsibilities"
        ]
        
        for selector in req_selectors:
            try:
                element = soup.select_one(selector)
                if element:
                    items = element.find_all(['li', 'p'])
                    for item in items:
                        text = item.get_text(strip=True)
                        if text and len(text) > 10:
                            requirements.append(text)
            except:
                continue
        
        return requirements[:10]
    
    def extract_benefits(self, soup):
        benefits = []
        
        benefit_selectors = [
            ".benefits",
            "[class*='benefit']",
            ".perks",
            ".compensation"
        ]
        
        for selector in benefit_selectors:
            try:
                element = soup.select_one(selector)
                if element:
                    items = element.find_all(['li', 'p'])
                    for item in items:
                        text = item.get_text(strip=True)
                        if text and len(text) > 5:
                            benefits.append(text)
            except:
                continue
        
        return benefits[:10]
    
    def extract_posted_date(self, soup):
        selectors = [
            ".posted-date",
            "[class*='date']",
            ".job-date",
            ".posting-date"
        ]
        
        for selector in selectors:
            try:
                element = soup.select_one(selector)
                if element and element.get_text(strip=True):
                    return element.get_text(strip=True)
            except:
                continue
        
        return None
    
    def scrape_job(self, url):
        try:
            self.setup_driver()
            job_data = self.extract_job_data(url)
            return job_data
            
        except Exception as e:
            logger.error(f"Scraping failed for URL {url}: {str(e)}")
            raise
        finally:
            if self.driver:
                self.driver.quit()
                logger.info("WebDriver closed")
    
    def save_to_json(self, job_data, filename="scraped_job_data.json"):
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(asdict(job_data), f, indent=2, ensure_ascii=False)
            logger.info(f"Data saved to {filename}")
        except Exception as e:
            logger.error(f"Failed to save data: {str(e)}")
            raise


def main():
    target_url = "https://careers-aeieng.icims.com/jobs/5417/engineering-data-analyst/job?mobile=false&width=1920&height=500&bga=true&needsRedirect=false&jan1offset=330&jun1offset=330"
    
    try:
        scraper = JobScraper(headless=False)
        
        logger.info("Starting job scraping process...")
        job_data = scraper.scrape_job(target_url)
        
        print("\n" + "="*50)
        print("SCRAPED JOB DATA")
        print("="*50)
        print(f"Job ID: {job_data.job_id}")
        print(f"Title: {job_data.title}")
        print(f"Company: {job_data.company}")
        print(f"Location: {job_data.location}")
        print(f"Job Type: {job_data.job_type}")
        print(f"Salary: {job_data.salary_range}")
        print(f"Posted Date: {job_data.posted_date}")
        print(f"Application URL: {job_data.application_url}")
        print(f"Scraped At: {job_data.scraped_at}")
        
        print(f"\nDescription (first 200 chars):")
        print(f"{job_data.description[:200]}...")
        
        print(f"\nRequirements ({len(job_data.requirements)} found):")
        for i, req in enumerate(job_data.requirements[:5], 1):
            print(f"{i}. {req}")
        
        print(f"\nBenefits ({len(job_data.benefits)} found):")
        for i, benefit in enumerate(job_data.benefits[:5], 1):
            print(f"{i}. {benefit}")
        
        scraper.save_to_json(job_data)
        
        print(f"\nScraping completed successfully!")
        print(f"Data saved to: scraped_job_data.json")
        print(f"Logs saved to: scraper.log")
        
    except Exception as e:
        logger.error(f"Main execution failed: {str(e)}")
        print(f"Scraping failed: {str(e)}")


if __name__ == "__main__":
    main()