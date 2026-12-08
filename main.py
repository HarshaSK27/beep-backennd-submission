"""FastAPI entry point for the job feed search API."""
from pathlib import Path

from fastapi import FastAPI, Query

from jobfeed.feed import load, search

app = FastAPI(title="Job Feed Search API", version="1.0.0")
DATA_FILE = Path(__file__).parent / "data" / "jobs.json"


@app.get("/")
def root():
    return {"status": "ok", "endpoint": "/jobs", "docs": "/docs"}


@app.get("/jobs")
def get_jobs(
    city: str | None = Query(default=None),
    q: str | None = Query(default=None, description="Text to find in the job title"),
    fresher_only: bool = Query(default=True),
):
    jobs = load(DATA_FILE)
    return search(
        jobs,
        city=city,
        role_contains=q,
        fresher_only=fresher_only,
    )
