# backend/app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import rosters, queries, disruptions, reports

app = FastAPI(title="AI Crew Rostering")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(rosters.router, prefix="/api/roster", tags=["Roster"])

app.include_router(rosters.router)
app.include_router(queries.router)
app.include_router(disruptions.router)
app.include_router(reports.router)
