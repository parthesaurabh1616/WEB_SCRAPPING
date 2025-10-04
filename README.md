# Job Scraper

A web scraping solution for extracting job posting data from career websites.

## Features

- Web scraping with Selenium WebDriver
- Dynamic content handling
- Cookie management
- FastAPI REST API
- Data export in JSON and CSV formats
- Comprehensive testing

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the scraper:
```bash
python job_scraper.py
```

3. Start the API server:
```bash
python api_server.py
```

## Usage

### Command Line
```python
from job_scraper import JobScraper

scraper = JobScraper(headless=True)
job_data = scraper.scrape_job("https://example.com/job")
scraper.save_to_json(job_data, "output.json")
```

### API Endpoints
- GET `/` - API information
- GET `/health` - Health check
- POST `/scrape` - Scrape a job posting
- GET `/jobs` - Get all scraped jobs
- GET `/jobs/{job_id}` - Get specific job
- DELETE `/jobs/{job_id}` - Delete job
- GET `/jobs/{job_id}/export` - Export job data
- GET `/stats` - Get statistics

### API Documentation
Visit `http://localhost:8000/docs` for interactive API documentation.

## Testing

Run the test suite:
```bash
python test_scraper.py
```

## Configuration

Modify `config.py` to adjust scraping parameters, API settings, and CSS selectors.

## Data Structure

The scraper extracts the following job information:
- Job ID and title
- Company name and location
- Job type and salary range
- Job description
- Requirements and qualifications
- Benefits and perks
- Application URL and posting date
- Scraping timestamp

## Error Handling

The scraper includes comprehensive error handling for:
- Network connectivity issues
- Dynamic content loading failures
- Element not found exceptions
- Cookie consent handling
- Browser driver initialization errors

## Logging

All operations are logged to `scraper.log` with timestamps and detailed error messages.

## Requirements

- Python 3.8+
- Chrome browser
- Internet connection

## License

This project is for educational and demonstration purposes.