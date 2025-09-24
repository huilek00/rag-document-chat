# src/config.py
import os
from typing import List
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    """Application configuration settings"""
    
    # API Settings
    HOST: str = Field(default="0.0.0.0", description="API host")
    PORT: int = Field(default=8000, description="API port")
    DEBUG: bool = Field(default=False, description="Debug mode")
    
    # CORS Settings
    ALLOWED_ORIGINS: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:8501"], 
        description="Allowed CORS origins"
    )
    
    # Database Settings
    DATABASE_URL: str = Field(
        default="sqlite:///./rag_chat.db", 
        description="Database connection URL"
    )
    
    # File Upload Settings
    MAX_FILE_SIZE: int = Field(default=50 * 1024 * 1024, description="Max file size in bytes (50MB)")
    ALLOWED_FILE_TYPES: List[str] = Field(
        default=[".pdf", ".txt", ".docx"], 
        description="Allowed file extensions"
    )
    UPLOAD_DIR: str = Field(default="uploads", description="Upload directory")
    
    # RAG System Settings
    EMBEDDING_MODEL: str = Field(
        default="all-MiniLM-L6-v2", 
        description="Sentence transformer model name"
    )
    CHUNK_SIZE: int = Field(default=500, description="Text chunk size")
    CHUNK_OVERLAP: int = Field(default=50, description="Text chunk overlap")
    MAX_SEARCH_RESULTS: int = Field(default=8, description="Max search results")
    
    # LLM Settings
    GROQ_API_KEY: str = Field(description="Groq API key")
    LLM_MODEL: str = Field(default="llama-3.1-8b-instant", description="LLM model name")
    LLM_TEMPERATURE: float = Field(default=0.1, description="LLM temperature")
    MAX_TOKENS: int = Field(default=500, description="Max tokens for LLM response")
    
    # Security Settings (for future use)
    SECRET_KEY: str = Field(
        default="your-secret-key-change-this-in-production", 
        description="Secret key for JWT tokens"
    )
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
        default=30, 
        description="Access token expiration in minutes"
    )
    
    # Logging Settings
    LOG_LEVEL: str = Field(default="INFO", description="Logging level")
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Global settings instance
settings = Settings()

# Validate required settings
if not settings.GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is required. Please set it in your .env file.")

# Create directories
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs("data", exist_ok=True)