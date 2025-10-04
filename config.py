"""
Configuration for job scraper
"""

import os


class Config:
    BROWSER_CONFIG = {
        "headless": True,
        "timeout": 30,
        "window_size": "1920,1080",
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "disable_images": True,
    }
    
    SCRAPING_CONFIG = {
        "max_retries": 3,
        "retry_delay": 2,
        "page_load_timeout": 30,
        "implicit_wait": 10,
    }
    
    API_CONFIG = {
        "host": "0.0.0.0",
        "port": 8000,
        "reload": False,
        "workers": 1,
    }
    
    DATA_CONFIG = {
        "output_format": "json",
        "include_timestamp": True,
        "max_description_length": 2000,
        "max_requirements": 10,
        "max_benefits": 10,
    }
    
    LOGGING_CONFIG = {
        "level": "INFO",
        "format": "%(asctime)s - %(levelname)s - %(message)s",
        "file": "scraper.log",
    }
    
    TARGET_URLS = {
        "main_job": "https://careers-aeieng.icims.com/jobs/5417/engineering-data-analyst/job?mobile=false&width=1920&height=500&bga=true&needsRedirect=false&jan1offset=330&jun1offset=330",
        "base_url": "https://careers-aeieng.icims.com",
    }
    
    SELECTORS = {
        "title": [
            "h1.job-title",
            "h1[class*='title']",
            ".job-header h1",
            "h1",
            ".job-title"
        ],
        "company": [
            ".company-name",
            "[class*='company']",
            ".job-company",
            ".employer-name"
        ],
        "location": [
            ".job-location",
            "[class*='location']",
            ".location",
            ".job-address"
        ],
        "job_type": [
            ".job-type",
            "[class*='type']",
            ".employment-type"
        ],
        "salary": [
            ".salary",
            "[class*='salary']",
            ".compensation",
            ".pay-range"
        ],
        "description": [
            ".job-description",
            "[class*='description']",
            ".job-content",
            ".job-details",
            ".description"
        ],
        "requirements": [
            ".requirements",
            "[class*='requirement']",
            ".qualifications",
            ".skills",
            ".responsibilities"
        ],
        "benefits": [
            ".benefits",
            "[class*='benefit']",
            ".perks",
            ".compensation"
        ],
        "posted_date": [
            ".posted-date",
            "[class*='date']",
            ".job-date",
            ".posting-date"
        ],
        "cookie_buttons": [
            "button[id*='cookie']",
            "button[class*='cookie']",
            "button[class*='accept']",
            ".cookie-banner button",
            "#cookie-accept"
        ]
    }


def get_config():
    return Config()


def get_browser_options():
    config = get_config()
    return config.BROWSER_CONFIG


def get_scraping_options():
    config = get_config()
    return config.SCRAPING_CONFIG


def get_api_options():
    config = get_config()
    return config.API_CONFIG


def get_selectors():
    config = get_config()
    return config.SELECTORS


def get_target_urls():
    config = get_config()
    return config.TARGET_URLS


if __name__ == "__main__":
    config = get_config()
    print("Configuration loaded successfully!")
    print(f"Browser headless mode: {config.BROWSER_CONFIG['headless']}")
    print(f"API host: {config.API_CONFIG['host']}")
    print(f"Log level: {config.LOGGING_CONFIG['level']}")