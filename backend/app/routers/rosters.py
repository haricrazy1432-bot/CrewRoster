from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app import schemas, models
from app.db import get_db
from app.services import optimizers

router = APIRouter()

@router.post("/generate", response_model=List[schemas.AssignmentOut])
def generate_roster(req: schemas.GenerateRosterRequest, db: Session = Depends(get_db)):
    # Delete existing assignments in the date range/version
    db.query(models.Assignments).filter(
        models.Assignments.RosterStartDate >= req.start,
        models.Assignments.RosterEndDate <= req.end,
        models.Assignments.VersionTag == req.version
    ).delete()
    db.commit()

    # Generate new assignments (SQLAlchemy objects)
    new_assignments = optimizers.generate_roster(db, req.start, req.end, req.version)

    # Insert new assignments into DB
    db.add_all(new_assignments)
    db.commit()

    # Convert SQLAlchemy models to Pydantic models before returning
    return [schemas.AssignmentOut.model_validate(a) for a in new_assignments]
