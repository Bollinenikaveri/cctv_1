"""Application configuration helpers."""

from functools import lru_cache
from pathlib import Path
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings loaded from environment variables."""

    api_prefix: str = "/api/v1"
    mongo_uri: str = "mongodb://localhost:27017"
    database_name: str = "details"
    cors_origins: str | list[str] = "*"
    hf_api_key: str | None = None
    hf_model: str = "mistralai/Mixtral-8x7B-Instruct-v0.1"
    hf_api_url: str = "https://api-inference.huggingface.co/models"
    
    # JWT Authentication settings
    jwt_secret: str = "your-secret-key-change-this-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expiration_hours: int = 24
    
    # Google OAuth settings
    google_client_id: str = ""
    
    # Email configuration (Gmail SMTP)
    mail_username: str = ""
    mail_password: str = ""
    mail_from: str = ""
    mail_port: int = 587
    mail_server: str = "smtp.gmail.com"
    mail_starttls: bool = True
    mail_ssl_tls: bool = False

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, v):
        """Parse CORS origins from comma-separated string or return as-is if already a list."""
        if isinstance(v, str):
            if v == "*":
                return ["*"]
            # Split by comma and strip whitespace
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v

    model_config = SettingsConfigDict(
        # Look for .env file in project root (parent of backend directory)
        env_file=str(Path(__file__).resolve().parents[2] / ".env"),
        case_sensitive=False,
        extra="ignore"
    )


@lru_cache
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()
