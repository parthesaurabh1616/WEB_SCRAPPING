"""
FastAPI server for job scraper
"""

import json
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel, Field
import uvicorn

from job_scraper import JobScraper, JobData


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Job Scraper API",
    description="API for scraping job data",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

scraped_jobs = {}


class ScrapeRequest(BaseModel):
    url: str = Field(..., description="URL of the job posting to scrape")
    headless: bool = Field(True, description="Run browser in headless mode")


class ScrapeResponse(BaseModel):
    success: bool
    message: str
    job_id: Optional[str] = None
    data: Optional[Dict[str, Any]] = None


class JobResponse(BaseModel):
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


@app.get("/")
async def root():
    return {
        "message": "Job Scraper API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


@app.post("/scrape", response_model=ScrapeResponse)
async def scrape_job(request: ScrapeRequest, background_tasks: BackgroundTasks):
    try:
        logger.info(f"Received scrape request for URL: {request.url}")
        
        if not request.url.startswith(('http://', 'https://')):
            logger.error("Invalid URL format")
            raise HTTPException(status_code=400, detail="Invalid URL format")
        
        scraper = JobScraper(headless=request.headless)
        job_data = scraper.scrape_job(request.url)
        
        scraped_jobs[job_data.job_id] = job_data
        
        background_tasks.add_task(save_job_data, job_data)
        
        logger.info(f"Successfully scraped job: {job_data.title}")
        
        return ScrapeResponse(
            success=True,
            message=f"Successfully scraped job: {job_data.title}",
            job_id=job_data.job_id,
            data=job_data.__dict__
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Scraping failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Scraping failed: {str(e)}")


@app.get("/jobs", response_model=List[JobResponse])
async def get_all_jobs():
    try:
        jobs = []
        for job_data in scraped_jobs.values():
            jobs.append(JobResponse(**job_data.__dict__))
        
        logger.info(f"Retrieved {len(jobs)} jobs")
        return jobs
        
    except Exception as e:
        logger.error(f"Failed to retrieve jobs: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve jobs: {str(e)}")


@app.get("/jobs/{job_id}", response_model=JobResponse)
async def get_job_by_id(job_id: str):
    try:
        if job_id not in scraped_jobs:
            raise HTTPException(status_code=404, detail="Job not found")
        
        job_data = scraped_jobs[job_id]
        logger.info(f"Retrieved job: {job_data.title}")
        
        return JobResponse(**job_data.__dict__)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to retrieve job {job_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve job: {str(e)}")


@app.delete("/jobs/{job_id}")
async def delete_job(job_id: str):
    try:
        if job_id not in scraped_jobs:
            raise HTTPException(status_code=404, detail="Job not found")
        
        job_title = scraped_jobs[job_id].title
        del scraped_jobs[job_id]
        
        logger.info(f"Deleted job: {job_title}")
        return {"message": f"Job '{job_title}' deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete job {job_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to delete job: {str(e)}")


@app.get("/jobs/{job_id}/export")
async def export_job_data(job_id: str, format: str = "json"):
    try:
        if job_id not in scraped_jobs:
            raise HTTPException(status_code=404, detail="Job not found")
        
        job_data = scraped_jobs[job_id]
        
        if format == "json":
            filename = f"job_{job_id}_export.json"
            filepath = Path(filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(job_data.__dict__, f, indent=2, ensure_ascii=False, default=str)
            
            return FileResponse(
                path=filepath,
                filename=filename,
                media_type="application/json"
            )
        
        elif format == "csv":
            import pandas as pd
            
            df_data = {
                'job_id': [job_data.job_id],
                'title': [job_data.title],
                'company': [job_data.company],
                'location': [job_data.location],
                'job_type': [job_data.job_type],
                'salary_range': [job_data.salary_range],
                'description': [job_data.description],
                'requirements': ['; '.join(job_data.requirements)],
                'benefits': ['; '.join(job_data.benefits)],
                'application_url': [job_data.application_url],
                'posted_date': [job_data.posted_date],
                'scraped_at': [job_data.scraped_at]
            }
            
            df = pd.DataFrame(df_data)
            filename = f"job_{job_id}_export.csv"
            filepath = Path(filename)
            df.to_csv(filepath, index=False, encoding='utf-8')
            
            return FileResponse(
                path=filepath,
                filename=filename,
                media_type="text/csv"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to export job {job_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to export job: {str(e)}")


@app.get("/stats")
async def get_scraping_stats():
    try:
        total_jobs = len(scraped_jobs)
        
        if total_jobs == 0:
            return {
                "total_jobs": 0,
                "companies": [],
                "locations": [],
                "job_types": []
            }
        
        companies = list(set(job.company for job in scraped_jobs.values()))
        locations = list(set(job.location for job in scraped_jobs.values()))
        job_types = list(set(job.job_type for job in scraped_jobs.values() if job.job_type))
        
        return {
            "total_jobs": total_jobs,
            "companies": companies,
            "locations": locations,
            "job_types": job_types,
            "last_scraped": max(job.scraped_at for job in scraped_jobs.values()) if scraped_jobs else None
        }
        
    except Exception as e:
        logger.error(f"Failed to get stats: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get stats: {str(e)}")


def save_job_data(job_data: JobData):
    try:
        filename = f"job_{job_data.job_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(job_data.__dict__, f, indent=2, ensure_ascii=False, default=str)
        logger.info(f"Job data saved to {filename}")
    except Exception as e:
        logger.error(f"Failed to save job data: {str(e)}")


def run_server(host="0.0.0.0", port=8000, reload=False):
    uvicorn.run(
        "api_server:app",
        host=host,
        port=port,
        reload=reload,
        log_level="info"
    )


if __name__ == "__main__":
    run_server(reload=True)