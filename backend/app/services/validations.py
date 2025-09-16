# backend/app/services/validation.py
from datetime import timedelta, datetime
from sqlalchemy.orm import Session
from .. import models

def check_overlaps(db: Session, crew_id: int):
    q = (
        db.query(models.Assignments)
        .filter(models.Assignments.CrewID == crew_id)
        .order_by(models.Assignments.RosterStartDate)
        .all()
    )
    conflicts = []
    for prev, curr in zip(q, q[1:]):
        # compare date ranges; convert to datetime at midnight for consistency
        prev_end = datetime.combine(prev.RosterEndDate, datetime.min.time()) if prev.RosterEndDate else None
        curr_start = datetime.combine(curr.RosterStartDate, datetime.min.time()) if curr.RosterStartDate else None
        if prev_end and curr_start and curr_start <= prev_end:
            conflicts.append({
                "id": f"OL-{crew_id}-{curr.AssignmentID}",
                "type": "Overlap",
                "severity": "high",
                "message": f"Crew {crew_id} has overlapping duties between assignments {prev.AssignmentID} & {curr.AssignmentID}",
                "related": {"prev": prev.AssignmentID, "curr": curr.AssignmentID}
            })
    return conflicts

def check_quals(db: Session, assignment: models.Assignments):
    crew = db.query(models.Crew).get(assignment.CrewID)
    flight = db.query(models.Flights).get(assignment.FlightID)
    conflicts = []
    if crew and flight and crew.LicenseType and flight.AircraftType and crew.LicenseType != flight.AircraftType:
        conflicts.append({
            "id": f"QL-{assignment.AssignmentID}",
            "type": "Qualification",
            "severity": "high",
            "message": f"{crew.Name} not qualified for {flight.AircraftType}",
            "related": {"crewId": crew.CrewID, "flightId": flight.FlightID}
        })
    return conflicts

def check_rest_rules(db: Session, crew_id: int, min_rest_hours: int = 12):
    q = (
        db.query(models.Assignments)
        .filter(models.Assignments.CrewID == crew_id)
        .order_by(models.Assignments.RosterStartDate)
        .all()
    )
    conflicts = []
    from datetime import datetime, timedelta
    for prev, curr in zip(q, q[1:]):
        prev_end = datetime.combine(prev.RosterEndDate, datetime.min.time()) if prev.RosterEndDate else None
        curr_start = datetime.combine(curr.RosterStartDate, datetime.min.time()) if curr.RosterStartDate else None
        if prev_end and curr_start:
            rest = (curr_start - prev_end).total_seconds() / 3600.0
            if rest < min_rest_hours:
                conflicts.append({
                    "id": f"RS-{crew_id}-{curr.AssignmentID}",
                    "type": "Rest",
                    "severity": "medium",
                    "message": f"Crew {crew_id} rest {rest:.1f}h < {min_rest_hours}h",
                    "related": {"prev": prev.AssignmentID, "curr": curr.AssignmentID}
                })
    return conflicts
