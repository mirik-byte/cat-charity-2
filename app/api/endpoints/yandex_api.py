"""Эндпоинт формирования отчёта на Яндекс.Диске."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_async_session
from app.core.user import current_superuser
from app.core.yandex_client import YandexDiskClient, get_yandex_client
from app.crud.charity_project import charity_project_crud
from app.services.yandex_api import create_simple_report

NO_PROJECTS_DETAIL = 'Нет закрытых проектов для отчёта'
REPORT_FAILED_DETAIL = 'Не удалось создать отчёт'

router = APIRouter()


@router.post(
    '/',
    response_model=str,
    dependencies=[Depends(current_superuser)],
)
async def create_report(
    session: AsyncSession = Depends(get_async_session),
    client: YandexDiskClient = Depends(get_yandex_client),
) -> str:
    """Сформировать Excel-отчёт по закрытым проектам и вернуть ссылку.

    Доступно только суперпользователю. В отчёт попадают закрытые
    проекты, отсортированные по скорости сбора средств.
    """
    projects = await charity_project_crud.get_projects_by_completion_rate(
        session
    )
    if not projects:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=NO_PROJECTS_DETAIL,
        )
    try:
        async with client:
            return await create_simple_report(projects, client)
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=REPORT_FAILED_DETAIL,
        ) from error
