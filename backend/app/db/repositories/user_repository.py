"""
User Repository
Handles database operations for users table.
"""

from typing import Optional
from uuid import UUID, uuid4
from datetime import datetime, timezone
from supabase import Client

from app.db.supabase import Tables


class UserRepository:
    """Repository for user database operations."""
    
    def __init__(self, db: Client):
        self.db = db
        self.table = Tables.USERS
    
    async def get_by_id(self, user_id: UUID) -> Optional[dict]:
        """Get user by ID."""
        result = self.db.table(self.table).select("*").eq("id", str(user_id)).execute()
        return result.data[0] if result.data else None
    
    async def get_by_session(self, session_id: str) -> Optional[dict]:
        """Get user by session ID."""
        result = self.db.table(self.table).select("*").eq("session_id", session_id).execute()
        return result.data[0] if result.data else None
    
    async def create(self, session_id: str) -> dict:
        """Create a new user."""
        user_data = {
            "id": str(uuid4()),
            "session_id": session_id,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "last_active_at": datetime.now(timezone.utc).isoformat()
        }
        result = self.db.table(self.table).insert(user_data).execute()
        return result.data[0]
    
    async def get_or_create(self, session_id: str) -> dict:
        """Get existing user by session or create new one."""
        user = await self.get_by_session(session_id)
        if user:
            # Update last active timestamp
            await self.update_last_active(UUID(user["id"]))
            return user
        return await self.create(session_id)
    
    async def update_last_active(self, user_id: UUID) -> None:
        """Update user's last active timestamp."""
        self.db.table(self.table).update({
            "last_active_at": datetime.now(timezone.utc).isoformat()
        }).eq("id", str(user_id)).execute()
    
    async def delete(self, user_id: UUID) -> bool:
        """Delete a user (cascades to related data)."""
        result = self.db.table(self.table).delete().eq("id", str(user_id)).execute()
        return len(result.data) > 0
