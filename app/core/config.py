from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"

# typing import Optional
class Settings(BaseSettings):
    APP_NAME: str = "Summarization Tool"
    UPLOAD_DIR: Path = DATA_DIR / "uploads"
    PROCESSED_DIR: Path = DATA_DIR / "processed"
    ALLOWED_EXTENSIONS: tuple = (".pdf", ".png", ".jpg", ".jpeg")
    OCR_DPI: int = 150
    BART_MAX_TOKENS: int = 900  
    DEVICE: str = "cuda" if False else "cpu" 
    MAX_UPLOAD_MB: int = 50
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

# from typing import Optional
@lru_cache()
def get_settings() -> Settings:
    return Settings()