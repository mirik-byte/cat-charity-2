"""Бизнес-валидация для CharityProject."""
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import (
    FullAmountBelowInvested,
    ProjectClosedForEdit,
    ProjectHasInvestments,
    ProjectNameTaken,
    ProjectNotFound,
)
from app.crud.charity_project import charity_project_crud
from app.models.charity_project import CharityProject


async def check_name_unique(
    name: str,
    session: AsyncSession,
    exclude_id: int | None = None,
) -> None:
    """Имя не занято другим проектом (кроме exclude_id при PATCH)."""
    existing = await charity_project_crud.get_by_name(name, session)
    if existing is not None and existing.id != exclude_id:
        raise ProjectNameTaken()


def check_project_exists(
    project: CharityProject | None,
) -> CharityProject:
    """Проект найден; иначе 404."""
    if project is None:
        raise ProjectNotFound()
    return project


def check_project_editable(project: CharityProject) -> None:
    """Закрытый проект редактировать нельзя."""
    if project.fully_invested:
        raise ProjectClosedForEdit()


def check_full_amount_ge_invested(
    full_amount: int,
    project: CharityProject,
) -> None:
    """full_amount не меньше уже вложенной суммы."""
    if full_amount < project.invested_amount:
        raise FullAmountBelowInvested()


def check_project_has_no_investments(project: CharityProject) -> None:
    """Проект без инвестиций можно удалять."""
    if project.invested_amount > 0 or project.fully_invested:
        raise ProjectHasInvestments()
