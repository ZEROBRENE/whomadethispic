from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os

from api import routes

app = FastAPI(title="WhoMadeThisPic API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(routes.router)

@app.get("/")
async def root():
    return {
        "name": "WhoMadeThisPic",
        "version": "0.1.0",
        "description": "Local-first image forensics and provenance investigation.",
    }
