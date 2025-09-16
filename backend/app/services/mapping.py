# backend/app/services/mapping.py
from datetime import datetime
from .. import models

def to_ui_assignment(db, a: models.Assignments):
    f = db.query(models.Flights).get(a.FlightID)
    c = db.query(models.Crew).get(a.CrewID)
    return {
        "AssignmentID": a.AssignmentID,
        "flightNumber": f.FlightNumber if f else None,
        "CrewName": c.Name if c else None,
        "role": a.Role,
        "rosterStartDate": a.RosterStartDate.isoformat() if a.RosterStartDate else None,
        "rosterEndDate": a.RosterEndDate.isoformat() if a.RosterEndDate else None,
        "dutyHours": a.DutyHours,
        "notes": a.notes
    }
