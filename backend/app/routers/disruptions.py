# backend/app/routers/disruptions.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..db import get_db
from .. import models, schemas
from datetime import datetime

router = APIRouter(prefix="/api/disruptions", tags=["disruptions"])

@router.post("")
def report(d: schemas.DisruptionIn, db: Session = Depends(get_db)):
    x = models.Disruptions(
        FlightID=d.flightId,
        CrewID=d.crewId,
        Type=d.type,
        ReportedAt=d.reportedAt,
        Notes=d.notes
    )
    db.add(x)
    db.commit()
    db.refresh(x)
    return {"id": x.DisruptionID}

@router.get("")
def list_all(db: Session = Depends(get_db)):
    rows = db.query(models.Disruptions).order_by(models.Disruptions.ReportedAt.desc()).limit(200).all()
    out = []
    for r in rows:
        out.append({
            "DisruptionID": r.DisruptionID,
            "FlightID": r.FlightID,
            "CrewID": r.CrewID,
            "Type": r.Type,
            "ReportedAt": r.ReportedAt.isoformat() if r.ReportedAt else None,
            "Notes": r.Notes
        })
    return out
