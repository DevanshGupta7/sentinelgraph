from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "SentinelGraph"
    APP_DESCRIPTION: str = "An intelligent API security gateway"
    APP_VERSION: str = "0.1.0"

    ENVIRONMENT: str = "development"

    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "sentinelgraph.log"

    # Gateway runtime only. Loading settings does not open a connection.
    DATABASE_URL: SecretStr | None = None
    DATABASE_POOL_SIZE: int = Field(default=5, ge=1, le=100)
    DATABASE_MAX_OVERFLOW: int = Field(default=0, ge=0, le=100)
    DATABASE_POOL_TIMEOUT: float = Field(default=5.0, gt=0, allow_inf_nan=False)
    DATABASE_CONNECT_TIMEOUT: int = Field(default=5, ge=1)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        hide_input_in_errors=True,
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
