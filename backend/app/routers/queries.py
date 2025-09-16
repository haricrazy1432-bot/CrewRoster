# backend/app/routers/queries.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import date
from ..db import get_db
from .. import models

router = APIRouter(prefix="/api/q", tags=["queries"])

@router.get("/roster-by-date")
def roster_by_date(d: date, db: Session = Depends(get_db)):
    # selects assignments that include the date (since RosterStartDate/EndDate are DATE columns)
    q = (
        db.query(models.Assignments)
        .filter(models.Assignments.RosterStartDate <= d, models.Assignments.RosterEndDate >= d)
        .all()
    )
    out = []
    for a in q:
        f = db.query(models.Flights).get(a.FlightID)
        c = db.query(models.Crew).get(a.CrewID)
        out.append({
            "AssignmentID": a.AssignmentID,
            "flight": f.FlightNumber if f else None,
            "crew": c.Name if c else None,
            "role": a.Role,
            "start": a.RosterStartDate.isoformat() if a.RosterStartDate else None,
            "end": a.RosterEndDate.isoformat() if a.RosterEndDate else None,
        })
    return out

@router.get("/crew-on-flight")
def crew_on_flight(flight_number: str, d: date = None, db: Session = Depends(get_db)):
    f = db.query(models.Flights).filter(models.Flights.FlightNumber == flight_number).first()
    if not f:
        return []
    q = db.query(models.Assignments).filter(models.Assignments.FlightID == f.FlightID).all()
    res = []
    for a in q:
        c = db.query(models.Crew).get(a.CrewID)
        res.append({"crew": c.Name if c else None, "role": a.Role})
    return res

@router.get("/who-is-free")
def who_is_free(d: date, role: str, db: Session = Depends(get_db)):
    busy_ids = {a.CrewID for a in db.query(models.Assignments).filter(models.Assignments.RosterStartDate <= d, models.Assignments.RosterEndDate >= d).all()}
    free = db.query(models.Crew).filter(models.Crew.Role == role).all()
    return [{"crewId": c.CrewID, "name": c.Name} for c in free if c.CrewID not in busy_ids]

@router.get("/utilization")
def utilization(d1: date, d2: date, db: Session = Depends(get_db)):
    crew = db.query(models.Crew).all()
    hours = {c.CrewID: 0.0 for c in crew}
    for a in db.query(models.Assignments).filter(models.Assignments.RosterStartDate >= d1, models.Assignments.RosterEndDate <= d2).all():
        # DutyHours stored in integers
        hours[a.CrewID] += (a.DutyHours or 0)
    avg = sum(hours.values()) / max(1, len(crew))
    return {"crewHours": hours, "avg": avg}
