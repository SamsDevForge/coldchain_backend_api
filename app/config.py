import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # CORS
    CORS_ORIGINS: str = os.getenv("CORS_ORIGINS", "*")
    
    # Thresholds for Alerts
    MAX_TEMP_STORAGE_1: float = 8.0
    MAX_TEMP_STORAGE_2: float = 8.0
    MAX_HUMIDITY: float = 80.0
    STALE_DATA_SECONDS: int = 300  # 5 minutes without data is considered stale

    class Config:
        env_file = ".env"

settings = Settings()
