# backend/app/schemas.py
from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel

class AssignmentOut(BaseModel):
    AssignmentID: int
    CrewID: Optional[int]
    FlightID: Optional[int]
    Role: Optional[str]
    GeneratedAt: Optional[datetime]
    RosterStartDate: Optional[date]
    RosterEndDate: Optional[date]
    DutyHours: Optional[int]
    VersionTag: Optional[str]
    notes: Optional[str]

    model_config = {
        "from_attributes": True  # <-- allows Pydantic to read SQLAlchemy ORM objects
    }

class GenerateRosterRequest(BaseModel):
    start: date
    end: date
    version: Optional[str] = "v1"

class Conflict(BaseModel):
    id: str
    type: str
    severity: str
    message: str
    related: dict

class DisruptionIn(BaseModel):
    type: str
    flightId: Optional[int] = None
    crewId: Optional[int] = None
    reportedAt: datetime
    notes: Optional[str] = None
