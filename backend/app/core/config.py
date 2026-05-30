from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # ── App ──
    APP_NAME: str = "ATIRA"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False

    # ── Database ──
    DATABASE_URL: str = "postgresql+asyncpg://atira:atira_dev@atira-db:5432/atira"
    DATABASE_ECHO: bool = False

    # ── Redis ──
    REDIS_URL: str = "redis://atira-redis:6379/0"

    # ── Auth ──
    SECRET_KEY: str = "change-me-in-production-use-openssl-rand-hex-32"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_MINUTES: int = 1440  # 24 hours

    # ── Admin seed ──
    ADMIN_EMAIL: str = "admin@atira.local"
    ADMIN_PASSWORD: str = "admin"
    ADMIN_NAME: str = "ATIRA Admin"

    # ── External APIs ──
    NVD_API_KEY: str = ""  # Optional: increases rate limit from 5 to 50 req/30s
    GITHUB_TOKEN: str = ""  # Optional: increases rate limit

    # ── Celery ──
    CELERY_BROKER_URL: str = "redis://atira-redis:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://atira-redis:6379/2"

    model_config = {"env_file": ".env", "extra": "ignore"}


@lru_cache()
def get_settings() -> Settings:
    return Settings()
