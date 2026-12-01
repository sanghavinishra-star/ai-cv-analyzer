"""
Configuration settings for the AI CV Analyzer & System Design Platform.
"""
import os
from pydantic import BaseModel

class Settings(BaseModel):
    PROJECT_NAME: str = "TalentPulse AI - CV Analyzer & System Design Suite"
    PROJECT_VERSION: str = "1.0.0"
    API_V1_PREFIX: str = "/api/v1"
    
    # Server configuration
    HOST: str = os.getenv("HOST", "127.0.0.1")
    PORT: int = int(os.getenv("PORT", "8000"))
    DEBUG: bool = os.getenv("DEBUG", "False").lower() in ("true", "1", "yes")
    
    # File upload limits
    MAX_FILE_SIZE_BYTES: int = 15 * 1024 * 1024  # 15 MB
    ALLOWED_EXTENSIONS: set = {".pdf", ".docx", ".doc", ".txt"}
    
    # NLP & Scoring thresholds
    KEYWORD_STUFFING_Z_THRESHOLD: float = 3.2
    GENERIC_BUZZWORD_PENALTY_RATIO: float = 0.25
    MIN_RECOMMENDED_BULLETS_WITH_METRICS: float = 0.40  # At least 40% of bullets should have numbers

settings = Settings()
