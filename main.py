
from fastapi import FastAPI
from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from database.connection import get_db
from database.connection import engine, Base
import database.models

app = FastAPI(
    title="AI Wedding Photo Finder",
    description="AI-powered wedding photo discovery system",
    version="1.0.0"
)

Base.metadata.create_all(bind=engine)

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