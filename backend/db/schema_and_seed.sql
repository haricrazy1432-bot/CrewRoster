-- Crew table
CREATE TABLE Crew (
  CrewID INTEGER PRIMARY KEY AUTOINCREMENT,
  EmpCode TEXT,
  Name TEXT NOT NULL,
  Base TEXT,
  Role TEXT NOT NULL,
  LicenseType TEXT,
  LicenseExpiry DATE,
  LeaveStatus BOOLEAN DEFAULT 0
);

-- Flights table
CREATE TABLE Flights (
  FlightID INTEGER PRIMARY KEY AUTOINCREMENT,
  FlightNumber TEXT,
  Departure TEXT,
  Arrival TEXT,
  AircraftType TEXT,
  StartTime DATETIME,
  EndTime DATETIME
);

-- Rules table
CREATE TABLE Rules (
  RuleID INTEGER PRIMARY KEY AUTOINCREMENT,
  RuleName TEXT,
  MaxDailyDutyHours INTEGER,
  MinRestHours INTEGER,
  MaxFDPHours INTEGER,
  MaxWeeklyFlightHours INTEGER
);

-- Assignments table
CREATE TABLE Assignments (
  AssignmentID INTEGER PRIMARY KEY AUTOINCREMENT,
  CrewID INTEGER,
  FlightID INTEGER,
  Role TEXT,
  GeneratedAt DATETIME,
  RosterStartDate DATE,
  RosterEndDate DATE,
  DutyHours INTEGER,
  VersionTag TEXT,
  notes TEXT
);

-- Disruptions table
CREATE TABLE Disruptions (
  DisruptionID INTEGER PRIMARY KEY AUTOINCREMENT,
  FlightID INTEGER,
  CrewID INTEGER,
  Type TEXT,
  ReportedAt DATETIME,
  Notes TEXT
);

-- Insert DGCA rules (example)
INSERT INTO Rules (RuleName, MaxDailyDutyHours, MinRestHours, MaxFDPHours, MaxWeeklyFlightHours)
VALUES ('DGCA_DEFAULT', 8, 12, 14, 40);

-- Sample crew
INSERT INTO Crew (EmpCode, Name, Base, Role, LicenseType) VALUES
('P001', 'Capt. Arjun', 'DEL', 'Pilot', 'A320'),
('P002', 'FO. Meera', 'DEL', 'FirstOfficer', 'A320'),
('P003', 'CC. Rohan', 'DEL', 'CabinCrew', 'A320');

-- Sample flights
INSERT INTO Flights (FlightNumber, Departure, Arrival, AircraftType, StartTime, EndTime) VALUES
('6E101', 'DEL', 'BOM', 'A320', '2025-09-10 08:00:00', '2025-09-10 10:00:00'),
('6E102', 'BOM', 'DEL', 'A320', '2025-09-10 12:00:00', '2025-09-10 14:00:00');
