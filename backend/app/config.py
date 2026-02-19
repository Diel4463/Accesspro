from pydantic_settings import BaseSettings
from typing import Optional, List


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://accesspro:accesspro_dev_2024@localhost:5432/accesspro"
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    # JWT
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480
    # App
    ENVIRONMENT: str = "development"
    ALLOWED_ORIGINS: str = "*"
    # Admin seed
    FIRST_ADMIN_EMAIL: str = "admin@accesspro.com"
    FIRST_ADMIN_PASSWORD: str = "Admin@2024!"

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"

    @property
    def cors_origins(self) -> List[str]:
        if self.ALLOWED_ORIGINS == "*":
            return ["*"]
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",")]

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
