from functools import lru_cache
from pathlib import Path
from typing import Literal
from urllib.parse import urlparse

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Validated runtime settings; no database connection is created here."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "SolanumIA API"
    app_env: Literal["development", "test", "staging", "production"] = "development"
    api_v1_prefix: str = "/api/v1"
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:5173"])
    database_url: str | None = None
    image_max_bytes: int = Field(default=10 * 1024 * 1024, ge=1, le=50 * 1024 * 1024)
    image_max_pixels: int = Field(default=20_000_000, ge=1, le=100_000_000)
    image_max_dimension: int = Field(default=20_000, ge=32, le=50_000)
    # Kept unset by default so TensorFlow stays optional for the base API.
    experimental_model_path: Path | None = None
    experimental_model_sha256: str = (
        "6563b538f0e6515b7cbd1b1c134b26be942a275cbae28159e2d55a96b65301d0"
    )
    experimental_low_confidence_threshold: float = Field(default=0.70, ge=0.0, le=1.0)

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: str | list[str]) -> list[str]:
        if isinstance(value, str):
            value = [origin.strip() for origin in value.split(",") if origin.strip()]
        if "*" in value:
            raise ValueError(
                "CORS_ORIGINS must list explicit origins; wildcard origins are not allowed."
            )
        return value

    @field_validator("database_url", mode="before")
    @classmethod
    def empty_database_url_is_unset(cls, value: str | None) -> str | None:
        if not value:
            return None
        if urlparse(value).scheme not in {"postgresql", "postgresql+psycopg"}:
            raise ValueError("DATABASE_URL must use a PostgreSQL SQLAlchemy URL.")
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()
