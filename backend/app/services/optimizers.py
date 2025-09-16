import datetime
from sqlalchemy.orm import Session
from app import models
from ortools.sat.python import cp_model

# -------------------------------
# DGCA Rule Validator
# -------------------------------
class DGCAValidator:
    DAILY_LIMIT = 8      # Max 8 duty hours per day
    WEEKLY_LIMIT = 30    # Max 30 duty hours per week
    MIN_REST_HOURS = 12  # Minimum 12 hours rest between flights

    def check_rest(self, crew, flight, db: Session):
        last = db.query(models.Assignments).filter(
            models.Assignments.CrewID == crew.CrewID
        ).order_by(models.Assignments.RosterEndDate.desc()).first()

        if not last:
            return True

        last_end = (
            datetime.datetime.combine(last.RosterEndDate, datetime.time.min)
            if isinstance(last.RosterEndDate, datetime.date)
            else last.RosterEndDate
        )

        rest_gap = (flight.StartTime - last_end).total_seconds() / 3600
        return rest_gap >= self.MIN_REST_HOURS

    def check_daily(self, crew, flight, duty_hours, db: Session):
        start_date = flight.StartTime.date()
        total_hours = sum(
            a.DutyHours
            for a in db.query(models.Assignments).filter(
                models.Assignments.CrewID == crew.CrewID,
                models.Assignments.RosterStartDate == start_date,
            )
        )
        return (total_hours + duty_hours) <= self.DAILY_LIMIT

    def check_weekly(self, crew, flight, duty_hours, db: Session):
        year, week, _ = flight.StartTime.isocalendar()
        total_hours = sum(
            a.DutyHours
            for a in db.query(models.Assignments).filter(
                models.Assignments.CrewID == crew.CrewID
            )
            if a.RosterStartDate.isocalendar()[:2] == (year, week)
        )
        return (total_hours + duty_hours) <= self.WEEKLY_LIMIT

    def validate(self, crew, flight, duty_hours, db: Session):
        return (
            self.check_rest(crew, flight, db)
            and self.check_daily(crew, flight, duty_hours, db)
            and self.check_weekly(crew, flight, duty_hours, db)
        )


# -------------------------------
# OR-Tools + DGCA Optimizer
# -------------------------------
def generate_roster(db: Session, start, end, version="v1"):
    flights = db.query(models.Flights).filter(
        models.Flights.StartTime >= start, models.Flights.EndTime <= end
    ).all()
    crew = db.query(models.Crew).filter(models.Crew.LeaveStatus == False).all()

    if not flights or not crew:
        return []

    validator = DGCAValidator()

    captains = [c for c in crew if "captain" in c.Role.lower() or "cpt" in c.Role.lower()]
    fos = [c for c in crew if "officer" in c.Role.lower() or "fo" in c.Role.lower()]
    fas = [c for c in crew if "attendant" in c.Role.lower() or "cabin" in c.Role.lower() or "fa" in c.Role.lower()]

    assignments = []
    model = cp_model.CpModel()

    # Decision variables: assign crew to flights
    x = {}
    for f_idx, flight in enumerate(flights):
        for c in crew:
            x[(f_idx, c.CrewID)] = model.NewBoolVar(f"f{f_idx}_c{c.CrewID}")

    # Each flight must have 1 CPT, 1 FO, 1 FA
    for f_idx, flight in enumerate(flights):
        model.Add(sum(x[(f_idx, c.CrewID)] for c in captains) == 1)
        model.Add(sum(x[(f_idx, c.CrewID)] for c in fos) == 1)
        model.Add(sum(x[(f_idx, c.CrewID)] for c in fas) == 1)

    # Prevent overlapping flights for same crew
    for c in crew:
        for i, fi in enumerate(flights):
            for j, fj in enumerate(flights):
                if i >= j:
                    continue
                if not (fi.EndTime <= fj.StartTime or fj.EndTime <= fi.StartTime):
                    model.Add(x[(i, c.CrewID)] + x[(j, c.CrewID)] <= 1)

    # Optional: minimize max duty hours for workload balancing
    duty_hours = {}
    for c in crew:
        duty_hours[c.CrewID] = sum(
            x[(f_idx, c.CrewID)] * int((f.EndTime - f.StartTime).total_seconds() // 3600)
            for f_idx, f in enumerate(flights)
        )
    max_duty = model.NewIntVar(0, 1000, "max_duty")
    for c in crew:
        model.Add(duty_hours[c.CrewID] <= max_duty)
    model.Minimize(max_duty)

    # Solve
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 10
    status = solver.Solve(model)

    if status not in [cp_model.OPTIMAL, cp_model.FEASIBLE]:
        return []

    # Build assignment objects
    for f_idx, flight in enumerate(flights):
        for c in crew:
            if solver.Value(x[(f_idx, c.CrewID)]) == 1:
                duty_hours_val = int((flight.EndTime - flight.StartTime).total_seconds() // 3600)
                if not validator.validate(c, flight, duty_hours_val, db):
                    continue  # skip if DGCA rules fail

                role = "UNKNOWN"
                if c in captains:
                    role = "CPT"
                elif c in fos:
                    role = "FO"
                elif c in fas:
                    role = "FA"

                assignment = models.Assignments(
                    CrewID=c.CrewID,
                    FlightID=flight.FlightID,
                    Role=role,
                    GeneratedAt=flight.StartTime,
                    RosterStartDate=flight.StartTime.date(),
                    RosterEndDate=flight.EndTime.date(),
                    DutyHours=duty_hours_val,
                    VersionTag=version,
                    notes="Assigned",
                )
                assignments.append(assignment)

    return assignments
