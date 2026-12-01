"""Асинхронный клиент Яндекс.Диска для загрузки отчётов."""
from collections.abc import AsyncGenerator
from typing import Any

import httpx
from fastapi import HTTPException, status

from app.core.config import settings

DISK_API_BASE_URL = 'https://cloud-api.yandex.net/v1/disk'
REPORTS_FOLDER = 'QRKot Reports'
FOLDER_ALREADY_EXISTS = 409
HTTP_TIMEOUT_SECONDS = 30.0
TOKEN_MISSING_DETAIL = 'Токен Яндекс.Диска не настроен'
UPLOAD_URL_MISSING_DETAIL = 'Яндекс.Диск не вернул ссылку на загрузку'
PUBLIC_URL_MISSING_DETAIL = 'Яндекс.Диск не вернул публичную ссылку'


class YandexDiskClient:
    """Тонкая обёртка над REST API Яндекс.Диска."""

    def __init__(self, token: str) -> None:
        self._client = httpx.AsyncClient(
            base_url=DISK_API_BASE_URL,
            headers={'Authorization': f'OAuth {token}'},
            timeout=HTTP_TIMEOUT_SECONDS,
        )

    async def __aenter__(self) -> 'YandexDiskClient':
        await self._create_folder()
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        await self._client.aclose()

    async def _create_folder(self) -> None:
        """Создать папку отчётов; 409 значит, что она уже есть."""
        response = await self._client.put(
            '/resources',
            params={'path': f'app:/{REPORTS_FOLDER}'},
        )
        if response.status_code == FOLDER_ALREADY_EXISTS:
            return
        response.raise_for_status()

    async def create_excel_file(self, filename: str) -> tuple[str, str]:
        """Получить ссылку на загрузку и путь файла на Диске."""
        file_path = f'app:/{REPORTS_FOLDER}/{filename}'
        response = await self._client.get(
            '/resources/upload',
            params={'path': file_path, 'overwrite': 'true'},
        )
        response.raise_for_status()
        payload: dict[str, Any] = response.json()
        upload_url = payload.get('href')
        if not upload_url:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=UPLOAD_URL_MISSING_DETAIL,
            )
        return upload_url, file_path

    async def upload_file(self, upload_url: str, content: bytes) -> None:
        """Залить бинарник по одноразовой ссылке (без OAuth-заголовка)."""
        async with httpx.AsyncClient(
            timeout=HTTP_TIMEOUT_SECONDS
        ) as upload_client:
            response = await upload_client.put(upload_url, content=content)
            response.raise_for_status()

    async def publish_file(self, file_path: str) -> str:
        """Опубликовать файл и вернуть публичную ссылку."""
        publish = await self._client.put(
            '/resources/publish',
            params={'path': file_path},
        )
        publish.raise_for_status()
        info = await self._client.get(
            '/resources',
            params={'path': file_path, 'fields': 'public_url'},
        )
        info.raise_for_status()
        public_url = info.json().get('public_url')
        if not public_url:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=PUBLIC_URL_MISSING_DETAIL,
            )
        return public_url


async def get_yandex_client() -> AsyncGenerator[YandexDiskClient, None]:
    """FastAPI-зависимость: клиент Диска или 503 без токена."""
    if not settings.yandex_disk_token:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=TOKEN_MISSING_DETAIL,
        )
    async with YandexDiskClient(settings.yandex_disk_token) as client:
        yield client
