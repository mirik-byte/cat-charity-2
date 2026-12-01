"""CRUD для модели CharityProject."""
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.charity_project import CharityProject


def _to_datetime(value):
    """SQLite может отдать datetime как ISO-строку: приводим к datetime."""
    if isinstance(value, datetime):
        return value
    if isinstance(value, str):
        return datetime.fromisoformat(value)
    return value


def _completion_seconds(project: CharityProject) -> float:
    """Длительность сбора в секундах; безопасно к str/datetime."""
    create = _to_datetime(project.create_date)
    close = _to_datetime(project.close_date)
    if create is None or close is None:
        return float('inf')
    return (close - create).total_seconds()


class CRUDCharityProject(CRUDBase[CharityProject]):
    """CRUD-операции по целевым проектам."""

    async def get_by_name(
        self, name: str, session: AsyncSession
    ) -> CharityProject | None:
        result = await session.execute(
            select(CharityProject).where(CharityProject.name == name)
        )
        return result.scalars().first()

    async def get_projects_by_completion_rate(
        self, session: AsyncSession
    ) -> list[CharityProject]:
        """Закрытые проекты, отсортированные по скорости сбора."""
        result = await session.execute(
            select(CharityProject).where(
                CharityProject.fully_invested.is_(True)
            )
        )
        projects = list(result.scalars().all())
        projects.sort(key=_completion_seconds)
        return projects


charity_project_crud = CRUDCharityProject(CharityProject)
