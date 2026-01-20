"""
API v1 Router
Combines all v1 endpoint routers.
"""

from fastapi import APIRouter

from app.api.v1.tryon import router as tryon_router
from app.api.v1.images import router as images_router
from app.api.v1.history import router as history_router
from app.api.v1.health import router as health_router

api_router = APIRouter()

# Include all routers
api_router.include_router(health_router, prefix="/health", tags=["Health"])
api_router.include_router(images_router, prefix="/images", tags=["Images"])
api_router.include_router(tryon_router, prefix="/tryon", tags=["Try-On"])
api_router.include_router(history_router, prefix="/history", tags=["History"])
