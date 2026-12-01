"""Настройки приложения (pydantic-settings, читает .env)."""
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.constants import DATABASE_URL_DEFAULT


class Settings(BaseSettings):
    app_title: str = 'Благотворительный фонд поддержки котиков QRKot'
    app_description: str = 'Сервис для поддержки котиков'
    database_url: str = DATABASE_URL_DEFAULT

    # JWT-секрет. Дефолт нужен только для тестов и локальной разработки;
    # в prod обязательно переопределить через .env (см. .env.example).
    secret_key: str = 'SECRET_KEY_FOR_TESTS_DO_NOT_USE_IN_PROD'

    model_config = SettingsConfigDict(env_file='.env')


settings = Settings()
