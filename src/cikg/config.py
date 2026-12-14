from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="CIKG_")
    database_url: str = "sqlite:///cikg.db"
    busy_timeout_ms: int = Field(default=5000, ge=1, le=60000)

    registry_token: str | None = None
