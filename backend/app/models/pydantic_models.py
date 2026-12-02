from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class JobListing(BaseModel):
    job_id: str
    title: str
    company: str
    location: Optional[str] = None
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    source: str
    url: str
    description: Optional[str] = None
    match_score: Optional[float] = None
    status: str = "discovered"
    # AI Evaluation breakdowns
    matching_skills: list[str] = Field(default_factory=list)
    critical_missing_skills: list[str] = Field(default_factory=list)
    reasoning: Optional[str] = None

class SearchRequest(BaseModel):
    keywords: str
    location: Optional[str] = None
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    remote_only: bool = False
    sources: list[str] = ["indeed", "remoteok"]
    user_profile: Optional[str] = None  # resume text or skills

class ApplicationRequest(BaseModel):
    job_id: str
    resume_text: str
    cover_letter: Optional[str] = None
    applicant_name: str
    applicant_email: str

class ApplicationStatusUpdate(BaseModel):
    status: str
    notes: Optional[str] = None

class SearchResponse(BaseModel):
    jobs: list[JobListing]
    total: int
    status: str
    attempts: int = 1
    refined_query: Optional[str] = None
    reflection_notes: Optional[str] = None
    rejected: bool = False
    rejection_reason: Optional[str] = None

class AgentStateResponse(BaseModel):
    session_id: str
    status: str
    jobs_found: int
    message: str
