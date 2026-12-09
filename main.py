
from pathlib import Path

from fastapi import FastAPI, Depends
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from sqlalchemy import text

import database.models

from database.connection import get_db, engine, Base

from backend.routes.event_routes import router as event_router
from backend.routes.face_embedding_routes import router as face_embedding_router
from backend.routes.guest_session_routes import router as guest_session_router
from backend.routes.user_routes import router as user_router
from backend.routes.photo_routes import router as photo_router


app = FastAPI(
    title="AI Wedding Photo Finder",
    description="AI-powered wedding photo discovery system",
    version="1.0.0"
)


# Initialize database tables
Base.metadata.create_all(bind=engine)


# Register API routers
app.include_router(user_router)
app.include_router(event_router)
app.include_router(photo_router)
app.include_router(face_embedding_router)
app.include_router(guest_session_router)


# Frontend directory
FRONTEND_DIR = Path(__file__).resolve().parent / "frontend"


# Serve frontend files
app.mount(
    "/frontend",
    StaticFiles(directory=FRONTEND_DIR),
    name="frontend"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to AI Wedding Photo Finder API",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.get("/health/database")
def database_health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))

    return {
        "database": "connected",
        "status": "healthy"
    }
