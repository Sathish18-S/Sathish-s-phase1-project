import os
from pydantic_settings import BaseSettings
from pydantic import ConfigDict, Field
from typing import List, Optional


class Settings(BaseSettings):
    model_config = ConfigDict(env_file=".env", case_sensitive=True)

    PROJECT_NAME: str = "COIS – Clinical Orchestration Intelligence System"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"

    # Base directory
    BASE_DIR: str = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

    # Environment & Security
    SECRET_KEY: str = os.getenv(
        "SECRET_KEY", "cois-clinical-super-secret-key-2026-production-grade"
    )
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15  # Short-lived access tokens
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Database: Supports SQLite (dev), PostgreSQL (prod), MySQL (prod)
    # Format: postgresql+asyncpg://user:pass@host:port/db
    #         mysql+aiomysql://user:pass@host:port/db
    #         sqlite+aiosqlite:///./cois.db
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        f"sqlite+aiosqlite:///{os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'cois.db')).replace(os.sep, '/')}"
    )

    # Sync database URL for Alembic migrations
    SYNC_DATABASE_URL: str = os.getenv(
        "SYNC_DATABASE_URL",
        f"sqlite:///{os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'cois.db')).replace(os.sep, '/')}"
    )

    # Connection pool settings
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20
    DB_POOL_TIMEOUT: int = 30
    DB_POOL_RECYCLE: int = 3600

    # CORS
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
    ]

    # Upload Directories
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", os.path.join(BASE_DIR, "uploads"))
    ML_ARTIFACTS_DIR: str = os.getenv("ML_ARTIFACTS_DIR", os.path.join(BASE_DIR, "ml_artifacts"))

    # AI / Model Defaults
    DEVICE: str = "cpu"
    PNEUMONIA_MODEL_PATH: str = os.path.join(ML_ARTIFACTS_DIR, "pneumonia_resnet18.pt")

    # Redis (for caching, rate limiting, Celery)
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")

    # Rate Limiting
    RATE_LIMIT_DEFAULT: str = "100/minute"
    RATE_LIMIT_AUTH: str = "10/minute"
    RATE_LIMIT_AI: str = "20/minute"

    # Monitoring
    PROMETHEUS_ENABLED: bool = True

    # Audit Logging
    AUDIT_LOG_ENABLED: bool = True

    # File Storage (S3/MinIO compatible)
    S3_ENDPOINT_URL: Optional[str] = None
    S3_ACCESS_KEY: Optional[str] = None
    S3_SECRET_KEY: Optional[str] = None
    S3_BUCKET: Optional[str] = None
    S3_REGION: str = "us-east-1"


settings = Settings()

# Ensure required directories exist
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.ML_ARTIFACTS_DIR, exist_ok=True)