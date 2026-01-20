"""
Supabase Database Client
Handles connection to Supabase for database and storage operations.
"""

from supabase import create_client, Client
from functools import lru_cache
from app.config import settings


@lru_cache()
def get_supabase_client() -> Client:
    """
    Get cached Supabase client instance.
    Uses service role key for full database access.
    """
    if not settings.supabase_url or not settings.service_key:
        raise ValueError(
            "Supabase credentials not configured. "
            "Please set SUPABASE_URL and SUPABASE_SERVICE_KEY environment variables."
        )
    
    return create_client(
        settings.supabase_url,
        settings.service_key
    )


def get_db() -> Client:
    """Dependency injection for Supabase client."""
    return get_supabase_client()


# Storage bucket names
class StorageBuckets:
    """Supabase storage bucket names."""
    USER_PHOTOS = "user-photos"
    DRESS_IMAGES = "dress-images"
    RESULTS = "results"
    THUMBNAILS = "thumbnails"


# Table names
class Tables:
    """Database table names."""
    USERS = "users"
    IMAGES = "images"
    GENERATIONS = "generations"
    GENERATION_METADATA = "generation_metadata"
