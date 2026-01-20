"""
Health Check Endpoints
"""

from fastapi import APIRouter
from pydantic import BaseModel
from datetime import datetime, timezone
from typing import Optional

from app.config import settings
from app.db.supabase import get_db

router = APIRouter()


class HealthResponse(BaseModel):
    status: str
    timestamp: datetime
    version: str
    ai_provider: str
    database_connected: bool
    message: Optional[str] = None


@router.get("", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    db_connected = False
    message = None
    
    try:
        db = get_db()
        db.table("users").select("id").limit(1).execute()
        db_connected = True
    except Exception as e:
        message = f"Database error: {str(e)[:100]}"
    
    return HealthResponse(
        status="healthy" if db_connected else "degraded",
        timestamp=datetime.now(timezone.utc),
        version="1.0.0",
        ai_provider=settings.ai_provider,
        database_connected=db_connected,
        message=message
    )


@router.get("/ping")
async def ping():
    return {"ping": "pong"}
