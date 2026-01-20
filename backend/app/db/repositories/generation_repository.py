"""
Generation Repository
Handles database operations for generations and generation_metadata tables.
"""

from typing import Optional, List
from uuid import UUID, uuid4
from datetime import datetime, timezone
from supabase import Client

from app.db.supabase import Tables


class GenerationRepository:
    """Repository for generation database operations."""
    
    def __init__(self, db: Client):
        self.db = db
        self.table = Tables.GENERATIONS
        self.metadata_table = Tables.GENERATION_METADATA
    
    async def get_by_id(self, generation_id: UUID) -> Optional[dict]:
        """Get generation by ID with related images."""
        result = self.db.table(self.table).select(
            "*, user_image:images!user_image_id(*), "
            "dress_image:images!dress_image_id(*), "
            "result_image:images!result_image_id(*)"
        ).eq("id", str(generation_id)).execute()
        return result.data[0] if result.data else None
    
    async def get_by_user(
        self, 
        user_id: UUID, 
        limit: int = 20,
        offset: int = 0,
        status: Optional[str] = None
    ) -> List[dict]:
        """Get generations by user ID with pagination."""
        query = self.db.table(self.table).select(
            "*, user_image:images!user_image_id(id, url, thumbnail_url), "
            "dress_image:images!dress_image_id(id, url, thumbnail_url), "
            "result_image:images!result_image_id(id, url, thumbnail_url)"
        ).eq("user_id", str(user_id))
        
        if status:
            query = query.eq("status", status)
        
        result = query.order("created_at", desc=True).range(offset, offset + limit - 1).execute()
        return result.data
    
    async def count_by_user(self, user_id: UUID) -> int:
        """Count total generations for a user."""
        result = self.db.table(self.table).select("id", count="exact").eq("user_id", str(user_id)).execute()
        return result.count or 0
    
    async def create(
        self,
        user_id: UUID,
        user_image_id: UUID,
        dress_image_id: UUID,
        fit_preference: str = "regular",
        preserve_background: bool = True
    ) -> dict:
        """Create a new generation record."""
        generation_data = {
            "id": str(uuid4()),
            "user_id": str(user_id),
            "user_image_id": str(user_image_id),
            "dress_image_id": str(dress_image_id),
            "status": "pending",
            "progress": 0,
            "fit_preference": fit_preference,
            "preserve_background": preserve_background,
            "ai_provider": "placeholder",
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        result = self.db.table(self.table).insert(generation_data).execute()
        return result.data[0]
    
    async def update_status(
        self, 
        generation_id: UUID, 
        status: str,
        progress: Optional[int] = None,
        error_message: Optional[str] = None,
        result_image_id: Optional[UUID] = None,
        processing_time_ms: Optional[int] = None
    ) -> Optional[dict]:
        """Update generation status and related fields."""
        update_data = {"status": status}
        
        if progress is not None:
            update_data["progress"] = progress
        
        if error_message is not None:
            update_data["error_message"] = error_message
        
        if result_image_id is not None:
            update_data["result_image_id"] = str(result_image_id)
        
        if processing_time_ms is not None:
            update_data["processing_time_ms"] = processing_time_ms
        
        if status == "completed":
            update_data["completed_at"] = datetime.now(timezone.utc).isoformat()
            update_data["progress"] = 100
        
        result = self.db.table(self.table).update(update_data).eq("id", str(generation_id)).execute()
        return result.data[0] if result.data else None
    
    async def delete(self, generation_id: UUID) -> bool:
        """Delete a generation record."""
        # Delete metadata first
        self.db.table(self.metadata_table).delete().eq("generation_id", str(generation_id)).execute()
        # Delete generation
        result = self.db.table(self.table).delete().eq("id", str(generation_id)).execute()
        return len(result.data) > 0
    
    async def create_metadata(
        self,
        generation_id: UUID,
        user_agent: Optional[str] = None,
        ip_hash: Optional[str] = None,
        device_type: Optional[str] = None
    ) -> dict:
        """Create generation metadata."""
        metadata = {
            "id": str(uuid4()),
            "generation_id": str(generation_id),
            "user_agent": user_agent,
            "ip_hash": ip_hash,
            "device_type": device_type
        }
        result = self.db.table(self.metadata_table).insert(metadata).execute()
        return result.data[0]
