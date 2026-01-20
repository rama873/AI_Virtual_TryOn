"""
Image Service
Handles image processing, validation, and storage operations.
"""

from typing import Optional, Tuple
from uuid import UUID
from fastapi import UploadFile, HTTPException
from PIL import Image
import io

from supabase import Client
from app.db.repositories import ImageRepository
from app.services.storage_service import StorageService
from app.models.image import ImageType, ImageUploadResponse
from app.config import settings


class ImageService:
    """Service for image processing and management."""
    
    ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}
    THUMBNAIL_SIZE = (256, 256)
    MAX_DIMENSION = 2048
    
    def __init__(self, db: Client):
        self.db = db
        self.image_repo = ImageRepository(db)
        self.storage = StorageService(db)
    
    def _validate_image(self, file: UploadFile) -> None:
        """Validate uploaded image file."""
        # Check content type
        if file.content_type not in self.ALLOWED_TYPES:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Allowed: {', '.join(self.ALLOWED_TYPES)}"
            )
        
        # Check file size (if available)
        if file.size and file.size > settings.max_upload_size_bytes:
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Maximum size: {settings.max_upload_size_mb}MB"
            )
    
    async def _process_image(self, content: bytes) -> Tuple[bytes, int, int, bytes]:
        """
        Process image: resize if needed, create thumbnail.
        
        Returns:
            Tuple of (processed_bytes, width, height, thumbnail_bytes)
        """
        # Open image
        img = Image.open(io.BytesIO(content))
        
        # Convert to RGB if needed
        if img.mode in ('RGBA', 'P'):
            img = img.convert('RGB')
        
        original_width, original_height = img.size
        
        # Resize if too large
        if max(original_width, original_height) > self.MAX_DIMENSION:
            ratio = self.MAX_DIMENSION / max(original_width, original_height)
            new_size = (int(original_width * ratio), int(original_height * ratio))
            img = img.resize(new_size, Image.Resampling.LANCZOS)
        
        width, height = img.size
        
        # Save processed image
        processed_buffer = io.BytesIO()
        img.save(processed_buffer, format='JPEG', quality=90)
        processed_bytes = processed_buffer.getvalue()
        
        # Create thumbnail
        thumb = img.copy()
        thumb.thumbnail(self.THUMBNAIL_SIZE, Image.Resampling.LANCZOS)
        thumb_buffer = io.BytesIO()
        thumb.save(thumb_buffer, format='JPEG', quality=85)
        thumbnail_bytes = thumb_buffer.getvalue()
        
        return processed_bytes, width, height, thumbnail_bytes
    
    async def upload_image(
        self,
        file: UploadFile,
        user_id: UUID,
        image_type: ImageType
    ) -> ImageUploadResponse:
        """
        Upload and process an image.
        
        Args:
            file: The uploaded file
            user_id: User's UUID
            image_type: Type of image (user_photo, dress, result)
            
        Returns:
            ImageUploadResponse with URLs and dimensions
        """
        # Validate
        self._validate_image(file)
        
        # Read and process
        content = await file.read()
        processed_bytes, width, height, thumbnail_bytes = await self._process_image(content)
        
        # Upload main image
        storage_path, url = await self.storage.upload_bytes(
            processed_bytes,
            str(user_id),
            image_type,
            filename=file.filename or "image.jpg"
        )
        
        # Upload thumbnail
        thumb_path, thumbnail_url = await self.storage.upload_thumbnail(
            thumbnail_bytes,
            str(user_id)
        )
        
        # Save to database
        image_record = await self.image_repo.create(
            user_id=user_id,
            image_type=image_type.value,
            storage_path=storage_path,
            url=url,
            thumbnail_url=thumbnail_url,
            width=width,
            height=height,
            size_bytes=len(processed_bytes)
        )
        
        return ImageUploadResponse(
            id=UUID(image_record["id"]),
            url=url,
            thumbnail_url=thumbnail_url,
            width=width,
            height=height
        )
    
    async def get_image(self, image_id: UUID) -> Optional[dict]:
        """Get image by ID."""
        return await self.image_repo.get_by_id(image_id)
    
    async def delete_image(self, image_id: UUID) -> bool:
        """Delete an image and its files."""
        image = await self.image_repo.get_by_id(image_id)
        if not image:
            return False
        
        # Delete from database
        await self.image_repo.delete(image_id)
        
        # Storage cleanup would happen here (optional for MVP)
        
        return True
