from typing import Literal, Optional
from datetime import date
from pydantic import BaseModel


JobStatus = Literal["applied", "oa", "interview", "offer", "rejected", "ghosted"]

class JobCreate(BaseModel):
    title: str
    company: str
    date_applied: date
    description: Optional[str] = None
    location: Optional[str] = None
    source: Optional[str] = None
    date_posted: Optional[date] = None
    response_date: Optional[date] = None
    status: JobStatus = "applied"

class JobUpdate(BaseModel):
    title: Optional[str] = None
    company: Optional[str] = None
    date_applied: Optional[date] = None
    description: Optional[str] = None
    location: Optional[str] = None
    source: Optional[str] = None
    date_posted: Optional[date] = None
    response_date: Optional[date] = None
    status: Optional[JobStatus] = None



class EmailIngest(BaseModel):
    subject: str
    sender: str
    body: str
    received_date: date | None = None
