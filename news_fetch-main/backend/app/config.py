"""
Configuration Management
Handles all environment variables and application settings
"""

from pydantic_settings import BaseSettings
from pydantic import Field, field_validator
from typing import List, Optional, Tuple, Union
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Server Configuration
    server_host: str = Field(default="0.0.0.0", env="SERVER_HOST")
    server_port: int = Field(default=8000, env="SERVER_PORT")
    debug: bool = Field(default=False, env="DEBUG")
    environment: str = Field(default="development", env="ENVIRONMENT")
    
    # CORS Configuration
    cors_origins: List[str] = Field(
        default=[
            "http://localhost:5173",  # Vite default
            "http://localhost:3000",   # Common React dev server
            "http://localhost:3002",   # Alternative port
            "http://localhost:8080",   # Vue default
        ],
        env="CORS_ORIGINS"
    )
    
    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        """Parse CORS origins from comma-separated string or list"""
        if isinstance(v, str):
            # Split by comma and strip whitespace
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v
    
    # MySQL Database Configuration
    mysql_host: str = Field(default="localhost", env="MYSQL_HOST")
    mysql_port: int = Field(default=3306, env="MYSQL_PORT")
    mysql_user: str = Field(default="root", env="MYSQL_USER")
    mysql_password: str = Field(default="", env="MYSQL_PASSWORD")
    mysql_database: str = Field(default="news_media_db", env="MYSQL_DATABASE")
    mysql_pool_size: int = Field(default=10, env="MYSQL_POOL_SIZE")
    mysql_max_overflow: int = Field(default=20, env="MYSQL_MAX_OVERFLOW")
    
    # Pinecone Configuration
    pinecone_api_key: str = Field(default="", env="PINECONE_API_KEY")
    pinecone_environment: str = Field(default="us-east-1", env="PINECONE_ENVIRONMENT")
    pinecone_index_name: str = Field(default="news-articles", env="PINECONE_INDEX_NAME")
    pinecone_dimension: int = Field(default=768, env="PINECONE_DIMENSION")
    
    # Groq API Configuration
    groq_api_key: str = Field(default="", env="GROQ_API_KEY")
    groq_base_url: str = Field(
        default="https://api.groq.com",
        env="GROQ_BASE_URL"
    )
    groq_default_model: str = Field(
        default="llama-3.3-70b-versatile",
        env="GROQ_DEFAULT_MODEL"
    )
    groq_fallback_model: str = Field(
        default="llama-3.1-8b-instant",
        env="GROQ_FALLBACK_MODEL"
    )
    
    # Serp API Configuration (Google News Search)
    serp_api_key: str = Field(default="", env="SERP_API_KEY")
    serp_base_url: str = Field(
        default="https://serpapi.com",
        env="SERP_BASE_URL"
    )
    news_data_api_key: str = Field(default="", env="NEWS_DATA_API_KEY")
    news_data_base_url: str = Field(
        default="https://newsdata.io/api/1",
        env="NEWS_DATA_BASE_URL"
    )
    
    # Logging Configuration
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_file: str = Field(default="logs/app.log", env="LOG_FILE")
    log_format: str = Field(default="json", env="LOG_FORMAT")
    
    # Application Settings
    max_articles_per_fetch: int = Field(default=100, env="MAX_ARTICLES_PER_FETCH")
    article_processing_batch_size: int = Field(
        default=10,
        env="ARTICLE_PROCESSING_BATCH_SIZE"
    )
    credibility_cache_ttl: int = Field(default=3600, env="CREDIBILITY_CACHE_TTL")
    trend_update_interval: int = Field(default=1800, env="TREND_UPDATE_INTERVAL")
    
    @property
    def mysql_url(self) -> str:
        """Generate MySQL connection URL"""
        from urllib.parse import quote_plus
        # URL encode password to handle special characters
        encoded_password = quote_plus(self.mysql_password) if self.mysql_password else ""
        return (
            f"mysql+pymysql://{self.mysql_user}:{encoded_password}"
            f"@{self.mysql_host}:{self.mysql_port}/{self.mysql_database}"
        )
    
    @property
    def is_production(self) -> bool:
        """Check if running in production environment"""
        return self.environment.lower() == "production"
    
    @property
    def is_development(self) -> bool:
        """Check if running in development environment"""
        return self.environment.lower() == "development"
    
    def validate(self) -> Tuple[bool, List[str]]:
        """
        Validate environment variables
        
        Returns:
            Tuple of (is_valid, missing_vars)
        """
        from app.utils.env_validator import EnvironmentValidator
        is_valid, missing_vars, warnings = EnvironmentValidator.validate_all("phase_1.5")
        return is_valid, missing_vars
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8-sig"  # Handle BOM if present
        case_sensitive = False
        extra = "ignore"  # Ignore extra fields


# Global settings instance
settings = Settings()

# Validate environment on import (optional, can be disabled)
if __name__ != "__main__":
    try:
        from app.utils.env_validator import validate_environment
        # Only validate in development mode to avoid startup delays
        if settings.is_development:
            validate_environment("phase_1.5")
    except Exception:
        # Silently fail validation if there are issues
        pass

