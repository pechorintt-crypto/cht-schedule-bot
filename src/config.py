"""Конфигурация бота через pydantic-settings."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    BOT_TOKEN: str
    ADMIN_USER_IDS: str = ""
    TZ: str = "Europe/Moscow"
    LOG_LEVEL: str = "INFO"
    DB_PATH: str = "data/chkt.db"
    CACHE_DIR: str = "data/cache"
    SCHEDULE_UPDATE_INTERVAL_HOURS: int = 6

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()