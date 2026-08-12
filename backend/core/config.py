from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator
from typing import List, Any


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Gemini API
    gemini_api_key: str
    gemini_model: str = "gemini-1.5-flash"

    # Data paths
    data_path: str = "data"
    product_catalog: str = "product_catalog.csv"
    user_profiles: str = "user_profiles.csv"

    # API configuration
    api_host: str = "localhost"
    api_port: int = 8000
    cors_origins: str = "http://localhost:3000"

    # Feature flags
    enable_gap_detection: bool = True
    enable_review_enrichment: bool = True

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @property
    def cors_origins_list(self) -> List[str]:
        """Get CORS origins as a list."""
        return [origin.strip() for origin in self.cors_origins.split(",")]


# Global settings instance
settings = Settings()
