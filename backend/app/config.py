"""
Application Configuration
Loads settings from environment variables with sensible defaults.
"""

from pydantic_settings import BaseSettings
from typing import List
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Supabase Configuration
    supabase_url: str = ""
    supabase_anon_key: str = ""
    supabase_service_role_key: str = ""
    supabase_service_key: str = ""  # Alias for service_role_key
    
    @property
    def service_key(self) -> str:
        """Get service key from either env var."""
        return self.supabase_service_role_key or self.supabase_service_key
    
    # AI Provider
    ai_provider: str = "placeholder"
    replicate_api_key: str = ""
    
    # Application Settings
    cors_origins: str = "http://localhost:3000,http://localhost:5173"
    max_upload_size_mb: int = 10
    debug: bool = True
    
    # API Settings
    api_v1_prefix: str = "/api/v1"
    project_name: str = "Virtual Try-On MVP"
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins from comma-separated string."""
        return [origin.strip() for origin in self.cors_origins.split(",")]
    
    @property
    def max_upload_size_bytes(self) -> int:
        """Convert MB to bytes."""
        return self.max_upload_size_mb * 1024 * 1024
    
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": False,
        "extra": "ignore"
    }


@lru_cache()
def get_settings() -> Settings:
    """Cached settings instance."""
    return Settings()


settings = get_settings()
