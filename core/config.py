from pydantic_settings import BaseSettings
from typing import Optional
from dotenv import load_dotenv
import os

load_dotenv()

class Settings(BaseSettings):
    PROJECT_NAME: str = "AegisAI"
    VERSION: str = "0.1.0"
    API_V1_STR: str = "/api/v1"
    
    # Vector DB
    CHROMA_PERSIST_DIR: str = "./data/storage"
    
    # LLM Settings (Placeholder)
    OPENAI_API_KEY: Optional[str] = None
    USE_LOCAL_LLM: bool = False
    
    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
