"""Настройки приложения (pydantic-settings, читает .env)."""
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.constants import DATABASE_URL_DEFAULT


class Settings(BaseSettings):
    app_title: str = 'Благотворительный фонд поддержки котиков QRKot'
    app_description: str = 'Сервис для поддержки котиков'
    database_url: str = DATABASE_URL_DEFAULT

    secret_key: str = 'SECRET_KEY_FOR_TESTS_DO_NOT_USE_IN_PROD'

    yandex_disk_token: str | None = None
    report_format: str = '%d.%m.%Y'

    model_config = SettingsConfigDict(
        env_file='.env',
        extra='ignore',
    )


settings = Settings()
