"""
AI Evaluation Job Searcher for Software Engineers

This module provides functionality to search for recent AI evaluation jobs
targeted at software engineers. It can fetch and filter job listings from
various job boards and platforms.
"""

import json
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
from enum import Enum

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class JobLevel(Enum):
    """Job experience level"""
    ENTRY = "entry"
    JUNIOR = "junior"
    MID = "mid"
    SENIOR = "senior"
    LEAD = "lead"


class JobType(Enum):
    """Type of employment"""
    FULL_TIME = "full_time"
    CONTRACT = "contract"
    FREELANCE = "freelance"
    PART_TIME = "part_time"


@dataclass
class AIJob:
    """Represents an AI evaluation job posting"""
    id: str
    title: str
    company: str
    location: str
    description: str
    job_type: JobType
    level: JobLevel
    salary_range: Optional[Dict[str, float]]
    posted_date: datetime
    url: str
    skills_required: List[str]
    is_remote: bool
    company_rating: Optional[float] = None
    
    def to_dict(self) -> Dict:
        """Convert job to dictionary"""
        data = asdict(self)
        data['job_type'] = self.job_type.value
        data['level'] = self.level.value
        data['posted_date'] = self.posted_date.isoformat()
        return data


class AIJobSearcher:
    """Main class for searching AI evaluation jobs"""
    
    def __init__(self):
        """Initialize the job searcher"""
        self.jobs: List[AIJob] = []
        logger.info("AI Job Searcher initialized")
    
    def search_jobs(
        self,
        keywords: Optional[List[str]] = None,
        location: Optional[str] = None,
        job_level: Optional[JobLevel] = None,
        is_remote: Optional[bool] = None,
        days_posted: int = 7,
        min_salary: Optional[float] = None,
        max_results: int = 50
    ) -> List[AIJob]:
        """
        Search for AI evaluation jobs with specified filters
        
        Args:
            keywords: Job keywords to search for (e.g., ['AI', 'evaluation', 'testing'])
            location: Geographic location or country
            job_level: Experience level required
            is_remote: Filter for remote positions
            days_posted: Only show jobs posted within last N days
            min_salary: Minimum salary requirement
            max_results: Maximum number of results to return
            
        Returns:
            List of AIJob objects matching the criteria
        """
        if keywords is None:
            keywords = ['AI', 'evaluation', 'software engineer']
        
        logger.info(f"Searching for jobs with keywords: {keywords}")
        
        # Filter jobs based on criteria
        filtered_jobs = self._apply_filters(
            keywords=keywords,
            location=location,
            job_level=job_level,
            is_remote=is_remote,
            days_posted=days_posted,
            min_salary=min_salary
        )
        
        # Sort by posted date (newest first)
        filtered_jobs.sort(key=lambda x: x.posted_date, reverse=True)
        
        logger.info(f"Found {len(filtered_jobs)} matching jobs")
        return filtered_jobs[:max_results]
    
    def _apply_filters(
        self,
        keywords: List[str],
        location: Optional[str],
        job_level: Optional[JobLevel],
        is_remote: Optional[bool],
        days_posted: int,
        min_salary: Optional[float]
    ) -> List[AIJob]:
        """Apply filters to job listings"""
        filtered = self.jobs
        
        # Filter by keywords
        if keywords:
            filtered = [
                job for job in filtered
                if any(kw.lower() in job.title.lower() or 
                       kw.lower() in job.description.lower()
                       for kw in keywords)
            ]
        
        # Filter by location
        if location:
            filtered = [
                job for job in filtered
                if location.lower() in job.location.lower()
            ]
        
        # Filter by job level
        if job_level:
            filtered = [job for job in filtered if job.level == job_level]
        
        # Filter by remote status
        if is_remote is not None:
            filtered = [job for job in filtered if job.is_remote == is_remote]
        
        # Filter by posting date
        cutoff_date = datetime.now() - timedelta(days=days_posted)
        filtered = [job for job in filtered if job.posted_date >= cutoff_date]
        
        # Filter by minimum salary
        if min_salary:
            filtered = [
                job for job in filtered
                if job.salary_range and job.salary_range.get('min', 0) >= min_salary
            ]
        
        return filtered
    
    def add_job(self, job: AIJob) -> None:
        """Add a job to the search results"""
        self.jobs.append(job)
        logger.info(f"Added job: {job.title} at {job.company}")
    
    def add_jobs_from_dict(self, jobs_data: List[Dict]) -> None:
        """Add multiple jobs from dictionary data"""
        for job_data in jobs_data:
            try:
                job = AIJob(
                    id=job_data['id'],
                    title=job_data['title'],
                    company=job_data['company'],
                    location=job_data['location'],
                    description=job_data['description'],
                    job_type=JobType(job_data['job_type']),
                    level=JobLevel(job_data['level']),
                    salary_range=job_data.get('salary_range'),
                    posted_date=datetime.fromisoformat(job_data['posted_date']),
                    url=job_data['url'],
                    skills_required=job_data.get('skills_required', []),
                    is_remote=job_data['is_remote'],
                    company_rating=job_data.get('company_rating')
                )
                self.add_job(job)
            except (KeyError, ValueError) as e:
                logger.error(f"Error adding job: {e}")
    
    def get_recent_jobs(self, days: int = 7) -> List[AIJob]:
        """Get jobs posted in the last N days"""
        cutoff_date = datetime.now() - timedelta(days=days)
        recent = [job for job in self.jobs if job.posted_date >= cutoff_date]
        logger.info(f"Found {len(recent)} jobs posted in last {days} days")
        return recent
    
    def get_jobs_by_company(self, company: str) -> List[AIJob]:
        """Get all jobs from a specific company"""
        return [job for job in self.jobs if company.lower() in job.company.lower()]
    
    def get_remote_jobs(self) -> List[AIJob]:
        """Get all remote job positions"""
        return [job for job in self.jobs if job.is_remote]
    
    def export_to_json(self, filename: str) -> None:
        """Export job listings to JSON file"""
        data = [job.to_dict() for job in self.jobs]
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        logger.info(f"Exported {len(self.jobs)} jobs to {filename}")
    
    def get_statistics(self) -> Dict:
        """Get statistics about current job listings"""
        if not self.jobs:
            return {}
        
        stats = {
            'total_jobs': len(self.jobs),
            'remote_jobs': len([j for j in self.jobs if j.is_remote]),
            'average_salary': self._calculate_avg_salary(),
            'companies': len(set(job.company for job in self.jobs)),
            'experience_levels': {level.value: len([j for j in self.jobs if j.level == level]) 
                                 for level in JobLevel},
            'job_types': {jtype.value: len([j for j in self.jobs if j.job_type == jtype]) 
                         for jtype in JobType}
        }
        return stats
    
    def _calculate_avg_salary(self) -> Optional[float]:
        """Calculate average salary from jobs with salary data"""
        salaries = []
        for job in self.jobs:
            if job.salary_range and 'min' in job.salary_range:
                salaries.append(job.salary_range['min'])
        return sum(salaries) / len(salaries) if salaries else None


def main():
    """Example usage of the AI Job Searcher"""
    searcher = AIJobSearcher()
    
    # Example jobs data
    sample_jobs = [
        {
            'id': '1',
            'title': 'AI Evaluation Engineer',
            'company': 'Tech Corp',
            'location': 'San Francisco, CA',
            'description': 'Looking for engineers to evaluate AI models',
            'job_type': 'full_time',
            'level': 'mid',
            'salary_range': {'min': 120000, 'max': 160000},
            'posted_date': datetime.now().isoformat(),
            'url': 'https://example.com/job1',
            'skills_required': ['Python', 'Machine Learning', 'Evaluation'],
            'is_remote': True,
            'company_rating': 4.5
        },
        {
            'id': '2',
            'title': 'Software Engineer - AI Testing',
            'company': 'AI Labs',
            'location': 'Remote',
            'description': 'Develop and maintain AI evaluation frameworks',
            'job_type': 'full_time',
            'level': 'senior',
            'salary_range': {'min': 150000, 'max': 200000},
            'posted_date': (datetime.now() - timedelta(days=2)).isoformat(),
            'url': 'https://example.com/job2',
            'skills_required': ['Python', 'System Design', 'Testing'],
            'is_remote': True,
            'company_rating': 4.8
        }
    ]
    
    # Add sample jobs
    searcher.add_jobs_from_dict(sample_jobs)
    
    # Search for jobs
    print("\n=== Recent AI Evaluation Jobs ===")
    recent_jobs = searcher.search_jobs(
        keywords=['AI', 'evaluation'],
        is_remote=True,
        days_posted=30
    )
    
    for job in recent_jobs:
        print(f"\n{job.title}")
        print(f"Company: {job.company}")
        print(f"Location: {job.location}")
        print(f"Level: {job.level.value}")
        print(f"Remote: {job.is_remote}")
    
    # Get statistics
    print("\n=== Job Statistics ===")
    stats = searcher.get_statistics()
    for key, value in stats.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
