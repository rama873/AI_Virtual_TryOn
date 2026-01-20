"""
History Endpoints
"""

from fastapi import APIRouter, HTTPException, Form
from uuid import UUID
from typing import Optional
import math

from app.db.supabase import get_db
from app.db.repositories import UserRepository, GenerationRepository
from app.models.generation import HistoryResponse, PaginatedHistoryResponse

router = APIRouter()


@router.get("", response_model=PaginatedHistoryResponse)
async def get_history(
    session_id: str,
    page: int = 1,
    page_size: int = 10
):
    """
    Get user's generation history (paginated).
    
    Query params:
    - session_id: User's session ID (required)
    - page: Page number (default: 1)
    - page_size: Items per page (default: 10, max: 50)
    """
    if page < 1:
        page = 1
    page_size = min(max(page_size, 1), 50)
    
    db = get_db()
    user_repo = UserRepository(db)
    gen_repo = GenerationRepository(db)
    
    # Get user
    user = await user_repo.get_by_session(session_id)
    if not user:
        return PaginatedHistoryResponse(
            items=[],
            total=0,
            page=page,
            page_size=page_size,
            total_pages=0
        )
    
    user_id = UUID(user["id"])
    offset = (page - 1) * page_size
    
    # Get generations
    generations = await gen_repo.get_by_user(user_id, limit=page_size, offset=offset)
    total = await gen_repo.count_by_user(user_id)
    
    # Transform to response
    items = []
    for gen in generations:
        items.append(HistoryResponse(
            id=UUID(gen["id"]),
            status=gen["status"],
            user_image_url=gen.get("user_image", {}).get("thumbnail_url"),
            dress_image_url=gen.get("dress_image", {}).get("thumbnail_url"),
            result_image_url=gen.get("result_image", {}).get("thumbnail_url"),
            created_at=gen["created_at"]
        ))
    
    return PaginatedHistoryResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size) if total > 0 else 0
    )


@router.delete("/{generation_id}")
async def delete_history_item(
    generation_id: UUID,
    session_id: str
):
    """Delete a history item."""
    db = get_db()
    user_repo = UserRepository(db)
    gen_repo = GenerationRepository(db)
    
    # Verify user owns this generation
    user = await user_repo.get_by_session(session_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    generation = await gen_repo.get_by_id(generation_id)
    if not generation:
        raise HTTPException(status_code=404, detail="Generation not found")
    
    if generation["user_id"] != user["id"]:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    # Delete
    await gen_repo.delete(generation_id)
    
    return {"message": "Deleted successfully", "id": str(generation_id)}
