"""
Image Models
Pydantic models for image-related request/response validation.
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID
from enum import Enum


class ImageType(str, Enum):
    """Valid image types."""
    USER_PHOTO = "user_photo"
    DRESS = "dress"
    RESULT = "result"


class ImageUploadResponse(BaseModel):
    """Response model for image upload."""
    id: UUID = Field(..., description="Unique image identifier")
    url: str = Field(..., description="Full URL to access the image")
    thumbnail_url: Optional[str] = Field(None, description="URL to thumbnail version")
    width: Optional[int] = Field(None, description="Image width in pixels")
    height: Optional[int] = Field(None, description="Image height in pixels")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "url": "https://xxx.supabase.co/storage/v1/object/public/user-photos/abc123.jpg",
                "thumbnail_url": "https://xxx.supabase.co/storage/v1/object/public/thumbnails/abc123_thumb.jpg",
                "width": 1024,
                "height": 768
            }
        }


class ImageResponse(BaseModel):
    """Full image response model."""
    id: UUID
    user_id: UUID
    type: ImageType
    storage_path: str
    url: str
    thumbnail_url: Optional[str] = None
    width: Optional[int] = None
    height: Optional[int] = None
    size_bytes: Optional[int] = None
    created_at: datetime
    
    class Config:
        from_attributes = True
