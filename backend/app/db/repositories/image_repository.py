"""
Image Repository
Handles database operations for images table.
"""

from typing import Optional, List
from uuid import UUID, uuid4
from datetime import datetime, timezone
from supabase import Client

from app.db.supabase import Tables


class ImageRepository:
    """Repository for image database operations."""
    
    def __init__(self, db: Client):
        self.db = db
        self.table = Tables.IMAGES
    
    async def get_by_id(self, image_id: UUID) -> Optional[dict]:
        """Get image by ID."""
        result = self.db.table(self.table).select("*").eq("id", str(image_id)).execute()
        return result.data[0] if result.data else None
    
    async def get_by_user(
        self, 
        user_id: UUID, 
        image_type: Optional[str] = None,
        limit: int = 50
    ) -> List[dict]:
        """Get images by user ID, optionally filtered by type."""
        query = self.db.table(self.table).select("*").eq("user_id", str(user_id))
        
        if image_type:
            query = query.eq("type", image_type)
        
        result = query.order("created_at", desc=True).limit(limit).execute()
        return result.data
    
    async def create(
        self,
        user_id: UUID,
        image_type: str,
        storage_path: str,
        url: str,
        thumbnail_url: Optional[str] = None,
        width: Optional[int] = None,
        height: Optional[int] = None,
        size_bytes: Optional[int] = None
    ) -> dict:
        """Create a new image record."""
        image_data = {
            "id": str(uuid4()),
            "user_id": str(user_id),
            "type": image_type,
            "storage_path": storage_path,
            "url": url,
            "thumbnail_url": thumbnail_url,
            "width": width,
            "height": height,
            "size_bytes": size_bytes,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        result = self.db.table(self.table).insert(image_data).execute()
        return result.data[0]
    
    async def update(self, image_id: UUID, **kwargs) -> Optional[dict]:
        """Update an image record."""
        result = self.db.table(self.table).update(kwargs).eq("id", str(image_id)).execute()
        return result.data[0] if result.data else None
    
    async def delete(self, image_id: UUID) -> bool:
        """Delete an image record."""
        result = self.db.table(self.table).delete().eq("id", str(image_id)).execute()
        return len(result.data) > 0
    
    async def delete_by_user(self, user_id: UUID) -> int:
        """Delete all images for a user."""
        result = self.db.table(self.table).delete().eq("user_id", str(user_id)).execute()
        return len(result.data)
