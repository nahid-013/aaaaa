from typing import Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "Hunt"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"

    # Database
    DATABASE_URL: str

    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Telegram / Frontend
    TELEGRAM_BOT_TOKEN: str
    TELEGRAM_MINI_APP_URL: Optional[str] = None
    FRONTEND_BASE_URL: str = "http://localhost:3000"

    # TON
    TON_API_KEY: str
    TON_WALLET_ADDRESS: str
    TON_NFT_COLLECTION_ADDRESS: Optional[str] = ""

    # Redis
    REDIS_URL: str = "redis://localhost:6379"

    # Networking
    PUBLIC_BASE_URL: str = "http://localhost:8000"
    BACKEND_CORS_ORIGINS: list[str] = Field(
        default_factory=lambda: [
            "https://plashingly-unobjected-vanetta.ngrok-free.dev",
            "http://localhost:3000",
            "http://127.0.0.1:3000",
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ]
    )

    # Environment
    ENVIRONMENT: str = "development"

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: str | list[str]) -> list[str]:
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        if isinstance(value, list):
            return value
        raise ValueError("BACKEND_CORS_ORIGINS must be a comma-separated string or a list")

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
