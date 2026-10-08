import os
from pydantic_settings import BaseSettings
from pydantic import ConfigDict
from typing import List

class Settings(BaseSettings):
    model_config = ConfigDict(env_file=".env", case_sensitive=True)

    PROJECT_NAME: str = "COIS – Clinical Orchestration Intelligence System"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # Base directory
    BASE_DIR: str = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    
    # Environment & Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "cois-clinical-super-secret-key-2026-production-grade")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours
    
    # Database: Absolute path to cois.db in backend directory for consistent session sharing
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", 
        f"sqlite:///{os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'cois.db')).replace(os.sep, '/')}"
    )
    
    # CORS
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "*"
    ]
    
    # Upload Directories
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", os.path.join(BASE_DIR, "uploads"))
    ML_ARTIFACTS_DIR: str = os.getenv("ML_ARTIFACTS_DIR", os.path.join(BASE_DIR, "ml_artifacts"))
    
    # AI / Model Defaults
    DEVICE: str = "cpu"
    PNEUMONIA_MODEL_PATH: str = os.path.join(ML_ARTIFACTS_DIR, "pneumonia_resnet18.pt")

settings = Settings()

# Ensure required directories exist
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.ML_ARTIFACTS_DIR, exist_ok=True)
