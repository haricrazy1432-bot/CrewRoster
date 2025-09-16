# backend/app/models.py
from sqlalchemy import Column, Integer, String, DateTime, Date, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship
from .db import Base
import datetime

class Crew(Base):
    __tablename__ = "Crew"
    CrewID = Column(Integer, primary_key=True, index=True, autoincrement=True)
    EmpCode = Column(String(30), unique=True, index=True)
    Name = Column(String(100), nullable=False)
    Base = Column(String(50))
    Role = Column(String(30))  # CPT, FO, FA
    LicenseType = Column(String(50))
    LicenseExpiry = Column(Date, nullable=True)
    LeaveStatus = Column(Boolean, default=False)

    assignments = relationship("Assignments", back_populates="crew")

class Flights(Base):
    __tablename__ = "Flights"
    FlightID = Column(Integer, primary_key=True, index=True, autoincrement=True)
    FlightNumber = Column(String(20), index=True)
    Departure = Column(String(50))
    Arrival = Column(String(50))
    AircraftType = Column(String(50))
    StartTime = Column(DateTime)
    EndTime = Column(DateTime)

    assignments = relationship("Assignments", back_populates="flight")

class Rules(Base):
    __tablename__ = "Rules"
    RuleID = Column(Integer, primary_key=True, autoincrement=True)
    RuleName = Column(String(100), unique=True)
    MaxDailyDutyHours = Column(Integer, nullable=True)
    MinRestHours = Column(Integer, nullable=True)
    MaxFDPHours = Column(Integer, nullable=True)
    MaxWeeklyFlightHours = Column(Integer, nullable=True)

class Assignments(Base):
    __tablename__ = "Assignments"
    AssignmentID = Column(Integer, primary_key=True, index=True, autoincrement=True)
    CrewID = Column(Integer, ForeignKey("Crew.CrewID"))
    FlightID = Column(Integer, ForeignKey("Flights.FlightID"))
    Role = Column(String(50))
    GeneratedAt = Column(DateTime, default=datetime.datetime.utcnow)
    RosterStartDate = Column(Date)  # matches your schema
    RosterEndDate = Column(Date)    # matches your schema
    DutyHours = Column(Integer)
    VersionTag = Column(String(30))
    notes = Column(Text, nullable=True)

    crew = relationship("Crew", back_populates="assignments")
    flight = relationship("Flights", back_populates="assignments")

class Disruptions(Base):
    __tablename__ = "Disruptions"
    DisruptionID = Column(Integer, primary_key=True, autoincrement=True)
    FlightID = Column(Integer, ForeignKey("Flights.FlightID"), nullable=True)
    CrewID = Column(Integer, ForeignKey("Crew.CrewID"), nullable=True)
    Type = Column(String(50))  # Delay, Cancel, Sick
    ReportedAt = Column(DateTime)
    Notes = Column(Text)

    # relationships are optional here
