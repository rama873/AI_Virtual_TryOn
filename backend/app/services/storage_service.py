"""
Storage Service
Handles file uploads and downloads to Supabase Storage.
"""

from typing import Optional, Tuple
from uuid import uuid4
from supabase import Client
from fastapi import UploadFile
import io

from app.db.supabase import StorageBuckets
from app.models.image import ImageType


class StorageService:
    """Service for Supabase storage operations."""
    
    def __init__(self, db: Client):
        self.db = db
        self.storage = db.storage
    
    def _get_bucket_for_type(self, image_type: ImageType) -> str:
        """Get the appropriate bucket for an image type."""
        bucket_map = {
            ImageType.USER_PHOTO: StorageBuckets.USER_PHOTOS,
            ImageType.DRESS: StorageBuckets.DRESS_IMAGES,
            ImageType.RESULT: StorageBuckets.RESULTS
        }
        return bucket_map.get(image_type, StorageBuckets.USER_PHOTOS)
    
    def _generate_file_path(self, user_id: str, filename: str) -> str:
        """Generate a unique file path for storage."""
        extension = filename.split(".")[-1] if "." in filename else "jpg"
        unique_id = str(uuid4())[:8]
        return f"{user_id}/{unique_id}.{extension}"
    
    async def upload_file(
        self,
        file: UploadFile,
        user_id: str,
        image_type: ImageType
    ) -> Tuple[str, str]:
        """
        Upload a file to Supabase storage.
        
        Returns:
            Tuple of (storage_path, public_url)
        """
        bucket = self._get_bucket_for_type(image_type)
        file_path = self._generate_file_path(user_id, file.filename or "image.jpg")
        
        # Read file content
        content = await file.read()
        
        # Upload to Supabase
        self.storage.from_(bucket).upload(
            file_path,
            content,
            file_options={"content-type": file.content_type or "image/jpeg"}
        )
        
        # Get public URL
        public_url = self.storage.from_(bucket).get_public_url(file_path)
        
        return file_path, public_url
    
    async def upload_bytes(
        self,
        content: bytes,
        user_id: str,
        image_type: ImageType,
        filename: str = "image.jpg",
        content_type: str = "image/jpeg"
    ) -> Tuple[str, str]:
        """
        Upload bytes directly to Supabase storage.
        
        Returns:
            Tuple of (storage_path, public_url)
        """
        bucket = self._get_bucket_for_type(image_type)
        file_path = self._generate_file_path(user_id, filename)
        
        # Upload to Supabase
        self.storage.from_(bucket).upload(
            file_path,
            content,
            file_options={"content-type": content_type}
        )
        
        # Get public URL
        public_url = self.storage.from_(bucket).get_public_url(file_path)
        
        return file_path, public_url
    
    async def upload_thumbnail(
        self,
        content: bytes,
        user_id: str,
        filename: str = "thumb.jpg"
    ) -> Tuple[str, str]:
        """
        Upload a thumbnail to the thumbnails bucket.
        
        Returns:
            Tuple of (storage_path, public_url)
        """
        file_path = self._generate_file_path(user_id, filename)
        
        self.storage.from_(StorageBuckets.THUMBNAILS).upload(
            file_path,
            content,
            file_options={"content-type": "image/jpeg"}
        )
        
        public_url = self.storage.from_(StorageBuckets.THUMBNAILS).get_public_url(file_path)
        
        return file_path, public_url
    
    async def delete_file(self, bucket: str, file_path: str) -> bool:
        """Delete a file from storage."""
        try:
            self.storage.from_(bucket).remove([file_path])
            return True
        except Exception:
            return False
    
    async def get_file_url(self, bucket: str, file_path: str) -> str:
        """Get public URL for a file."""
        return self.storage.from_(bucket).get_public_url(file_path)
