"""CRUD для модели CharityProject."""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.charity_project import CharityProject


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
        projects.sort(
            key=lambda project: (
                project.close_date - project.create_date
            ).total_seconds()
        )
        return projects


charity_project_crud = CRUDCharityProject(CharityProject)
