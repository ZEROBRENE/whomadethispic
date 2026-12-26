from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

from fastapi.staticfiles import StaticFiles

from api import repo, routes

app = FastAPI(title="WhoMadeThisPic API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["null"],  # frontend opened straight from disk
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(routes.router)
app.include_router(repo.router)
app.mount("/app", StaticFiles(directory=Path(__file__).parent.parent / "frontend", html=True), name="app")

@app.get("/")
async def root():
    return {
        "name": "WhoMadeThisPic",
        "version": "0.1.0",
        "description": "Local-first image forensics and provenance investigation.",
    }
