from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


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
    cors_origins: List[str] = ["http://localhost:3000"]

    # Feature flags
    enable_gap_detection: bool = True
    enable_review_enrichment: bool = True

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


# Global settings instance
settings = Settings()
