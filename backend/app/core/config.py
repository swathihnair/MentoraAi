from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # API
    PROJECT_NAME: str = "Mentora AI"
    VERSION: str = "1.0.0"
    API_V1_PREFIX: str = "/api/v1"
    DEBUG: bool = True
    
    # Database - MySQL
    DATABASE_URL: str = "mysql+pymysql://root:lachu9633@localhost:3306/mentora_db?charset=utf8mb4"
    
    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 10080  # 7 days
    
    # CORS
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"
    
    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(',')]
    
    # AI Provider
    AI_PROVIDER: str = "groq"
    OPENAI_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""
    GROQ_API_KEY: str = ""

    # Embeddings
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    EMBEDDING_DIMENSION: int = 1536

    # File Upload
    UPLOAD_DIR: str = "./uploads"
    MAX_UPLOAD_SIZE_MB: int = 50

    # Optional
    SUPABASE_URL: str = ""
    SUPABASE_KEY: str = ""
    GITHUB_API_TOKEN: str = ""
    YOUTUBE_API_KEY: str = ""
    
    # GitHub OAuth
    GITHUB_CLIENT_ID: str = ""
    GITHUB_CLIENT_SECRET: str = ""
    GITHUB_REDIRECT_URI: str = "http://localhost:8000/api/v1/coding/github/callback"
    
    # Frontend URL
    FRONTEND_URL: str = "http://localhost:5173"
    
    @property
    def database_url(self) -> str:
        """Get database URL from environment"""
        # Will read from .env file: DATABASE_URL
        return self.DATABASE_URL if hasattr(self, 'DATABASE_URL') and self.DATABASE_URL else "mysql+pymysql://root:lachu9633@localhost:3306/mentora_db?charset=utf8mb4"
    
    model_config = {
        "env_file": ".env",
        "case_sensitive": True,
        "extra": "ignore"  # Allow extra fields from .env
    }


settings = Settings()
