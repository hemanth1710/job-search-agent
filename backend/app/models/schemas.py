from sqlalchemy import Column, Integer, String, Text, DateTime, Float
from sqlalchemy.sql import func
from app.models.database import Base

class JobApplication(Base):
    __tablename__ = "job_applications"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String, unique=True, index=True)
    title = Column(String, nullable=False)
    company = Column(String, nullable=False)
    location = Column(String)
    salary_min = Column(Float)
    salary_max = Column(Float)
    source = Column(String)  # linkedin, indeed, remoteok
    url = Column(String)
    description = Column(Text)
    match_score = Column(Float)  # AI match score 0-100
    status = Column(String, default="discovered")  # discovered, applied, interview, rejected, offer
    applied_at = Column(DateTime, server_default=func.now())
    created_at = Column(DateTime, server_default=func.now())
    notes = Column(Text)
