"""
Generation Models
Pydantic models for try-on generation request/response validation.
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID
from enum import Enum


class FitPreference(str, Enum):
    """Clothing fit preference options."""
    TIGHT = "tight"
    REGULAR = "regular"
    LOOSE = "loose"


class GenerationStatus(str, Enum):
    """Generation processing status."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class TryOnRequest(BaseModel):
    """Request model for try-on generation (used with form data)."""
    fit_preference: FitPreference = Field(
        default=FitPreference.REGULAR,
        description="How the clothing should fit"
    )
    preserve_background: bool = Field(
        default=True,
        description="Whether to preserve the original background"
    )


class TryOnResponse(BaseModel):
    """Response model for try-on generation request."""
    id: UUID = Field(..., description="Generation ID for tracking")
    status: GenerationStatus = Field(..., description="Current processing status")
    result_image_url: Optional[str] = Field(None, description="URL to result image when completed")
    created_at: datetime = Field(..., description="When the generation was created")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "status": "processing",
                "result_image_url": None,
                "created_at": "2024-01-15T10:30:00Z"
            }
        }


class ImageSummary(BaseModel):
    """Minimal image info for history listings."""
    id: UUID
    url: str
    thumbnail_url: Optional[str] = None


class GenerationResponse(BaseModel):
    """Full generation response with details."""
    id: UUID
    status: GenerationStatus
    progress: int = Field(..., ge=0, le=100)
    fit_preference: FitPreference
    preserve_background: bool
    user_image: Optional[ImageSummary] = None
    dress_image: Optional[ImageSummary] = None
    result_image: Optional[ImageSummary] = None
    error_message: Optional[str] = None
    processing_time_ms: Optional[int] = None
    created_at: datetime
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class HistoryResponse(BaseModel):
    """Simplified generation for history listing."""
    id: UUID
    status: GenerationStatus
    user_image_url: Optional[str] = None
    dress_image_url: Optional[str] = None
    result_image_url: Optional[str] = None
    created_at: datetime


class PaginatedHistoryResponse(BaseModel):
    """Paginated history response."""
    items: List[HistoryResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
