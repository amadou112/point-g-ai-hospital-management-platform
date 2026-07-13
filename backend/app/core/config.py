from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Point G AI Hospital Management Platform"
    environment: str = "development"
    api_v1_prefix: str = "/api/v1"

    database_url: str = Field(
        default="postgresql+psycopg://pghmp:pghmp@localhost:5432/pghmp",
    )
    redis_url: str = Field(default="redis://localhost:6379/0")

    jwt_secret_key: str = Field(default="change-me-in-.env-never-use-in-production")
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    session_cookie_name: str = "pghmp_access_token"
    refresh_cookie_name: str = "pghmp_refresh_token"
    cookie_secure: bool = False

    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])

    # Dev-only convenience: when true, get_current_user skips the session-cookie
    # check and falls back to the seeded system_administrator user. Never set
    # true outside local development.
    disable_auth: bool = False


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
