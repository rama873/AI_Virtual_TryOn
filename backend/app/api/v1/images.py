"""
Image Upload Endpoints
"""

from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from uuid import UUID

from app.db.supabase import get_db
from app.db.repositories import UserRepository
from app.services.image_service import ImageService
from app.models.image import ImageType, ImageUploadResponse

router = APIRouter()


def get_session_id(x_session_id: str = "") -> str:
    """Extract session ID from header or generate one."""
    if not x_session_id:
        import uuid
        return str(uuid.uuid4())
    return x_session_id


@router.post("/upload", response_model=ImageUploadResponse)
async def upload_image(
    image: UploadFile = File(..., description="Image file to upload"),
    type: str = Form(..., description="Image type: user_photo, dress, or result"),
    session_id: str = Form(default="", description="User session ID")
):
    """
    Upload and store an image.
    
    Accepts multipart/form-data with:
    - image: The image file
    - type: user_photo | dress | result
    - session_id: Optional session identifier
    """
    # Validate image type
    try:
        image_type = ImageType(type)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid image type. Must be one of: {[t.value for t in ImageType]}"
        )
    
    db = get_db()
    
    # Get or create user
    user_repo = UserRepository(db)
    if not session_id:
        import uuid
        session_id = str(uuid.uuid4())
    
    user = await user_repo.get_or_create(session_id)
    user_id = UUID(user["id"])
    
    # Upload image
    image_service = ImageService(db)
    result = await image_service.upload_image(image, user_id, image_type)
    
    return result
