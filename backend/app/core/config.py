from functools import lru_cache
from typing import List
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables and .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "SmartSearch AI"
    app_env: str = "development"
    debug: bool = False
    api_v1_prefix: str = "/api"

    # Security
    secret_key: str = Field(
        default="dev-only-insecure-key-override-via-env",
        description="JWT signing key; override via SECRET_KEY env var.",
    )
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24

    # Database
    database_url: str = "sqlite:///./smartsearch_local.db"

    # CORS
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000"

    # Embeddings
    embedding_model_name: str = "all-MiniLM-L6-v2"
    embedding_dimension: int = 384
    embedding_backend: str = "sentence-transformers"

    # Default Hybrid Ranking Weights
    weight_semantic: float = 0.50
    weight_skill: float = 0.25
    weight_experience: float = 0.10
    weight_location: float = 0.10
    weight_employment_type: float = 0.05

    # Rate Limiting
    search_rate_limit: str = "30/minute"
    api_rate_limit: str = "120/minute"

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def is_postgres(self) -> bool:
        return self.database_url.startswith("postgresql")


@lru_cache()
def get_settings() -> Settings:
    return Settings()
