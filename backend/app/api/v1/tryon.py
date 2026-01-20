"""
Try-On Generation Endpoints
"""

from fastapi import APIRouter, UploadFile, File, Form, HTTPException, BackgroundTasks
from uuid import UUID
from datetime import datetime, timezone

from app.db.supabase import get_db
from app.db.repositories import UserRepository
from app.services.image_service import ImageService
from app.services.tryon_service import TryOnService
from app.models.generation import FitPreference, TryOnResponse, GenerationResponse
from app.models.image import ImageType

router = APIRouter()


@router.post("/generate", response_model=TryOnResponse)
async def generate_tryon(
    background_tasks: BackgroundTasks,
    user_image: UploadFile = File(..., description="User's photo"),
    dress_image: UploadFile = File(..., description="Dress/clothing image"),
    fit_preference: str = Form(default="regular", description="tight | regular | loose"),
    preserve_background: bool = Form(default=True, description="Keep original background"),
    session_id: str = Form(default="", description="User session ID")
):
    """
    Generate a virtual try-on image.
    
    Uploads both images and starts the generation process in the background.
    Returns immediately with a generation ID to track progress.
    """
    # Validate fit preference
    try:
        fit_pref = FitPreference(fit_preference)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid fit_preference. Must be: {[f.value for f in FitPreference]}"
        )
    
    db = get_db()
    
    # Get or create user
    user_repo = UserRepository(db)
    if not session_id:
        import uuid
        session_id = str(uuid.uuid4())
    
    user = await user_repo.get_or_create(session_id)
    user_id = UUID(user["id"])
    
    # Upload both images
    image_service = ImageService(db)
    
    user_img_result = await image_service.upload_image(
        user_image, user_id, ImageType.USER_PHOTO
    )
    dress_img_result = await image_service.upload_image(
        dress_image, user_id, ImageType.DRESS
    )
    
    # Create generation
    tryon_service = TryOnService(db)
    generation = await tryon_service.create_generation(
        user_id=user_id,
        user_image_id=user_img_result.id,
        dress_image_id=dress_img_result.id,
        fit_preference=fit_pref,
        preserve_background=preserve_background
    )
    
    # Process in background
    async def process():
        await tryon_service.process_generation(UUID(generation["id"]))
    
    background_tasks.add_task(process)
    
    return TryOnResponse(
        id=UUID(generation["id"]),
        status=generation["status"],
        result_image_url=None,
        created_at=datetime.now(timezone.utc)
    )


@router.get("/{generation_id}", response_model=GenerationResponse)
async def get_generation(generation_id: UUID):
    """Get status and result of a generation."""
    db = get_db()
    tryon_service = TryOnService(db)
    
    generation = await tryon_service.get_generation(generation_id)
    if not generation:
        raise HTTPException(status_code=404, detail="Generation not found")
    
    # Build response
    def extract_image(img_data):
        if not img_data:
            return None
        from app.models.generation import ImageSummary
        return ImageSummary(
            id=UUID(img_data["id"]),
            url=img_data.get("url", ""),
            thumbnail_url=img_data.get("thumbnail_url")
        )
    
    return GenerationResponse(
        id=UUID(generation["id"]),
        status=generation["status"],
        progress=generation.get("progress", 0),
        fit_preference=generation["fit_preference"],
        preserve_background=generation["preserve_background"],
        user_image=extract_image(generation.get("user_image")),
        dress_image=extract_image(generation.get("dress_image")),
        result_image=extract_image(generation.get("result_image")),
        error_message=generation.get("error_message"),
        processing_time_ms=generation.get("processing_time_ms"),
        created_at=generation["created_at"],
        completed_at=generation.get("completed_at")
    )


@router.post("/{generation_id}/regenerate", response_model=TryOnResponse)
async def regenerate_tryon(
    generation_id: UUID,
    background_tasks: BackgroundTasks
):
    """Regenerate using the same inputs as an existing generation."""
    db = get_db()
    tryon_service = TryOnService(db)
    
    try:
        new_generation = await tryon_service.regenerate(generation_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    
    # Process in background
    async def process():
        await tryon_service.process_generation(UUID(new_generation["id"]))
    
    background_tasks.add_task(process)
    
    return TryOnResponse(
        id=UUID(new_generation["id"]),
        status=new_generation["status"],
        result_image_url=None,
        created_at=datetime.now(timezone.utc)
    )
