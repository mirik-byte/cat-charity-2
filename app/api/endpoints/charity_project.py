"""Эндпоинты целевых проектов."""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_async_session
from app.core.user import current_superuser
from app.core.utils import utcnow
from app.crud.charity_project import charity_project_crud
from app.crud.donation import donation_crud
from app.schemas.charity_project import (
    CharityProjectCreate,
    CharityProjectDB,
    CharityProjectUpdate,
)
from app.services.investment import invest
from app.validators.charity_project import (
    check_full_amount_ge_invested,
    check_name_unique,
    check_project_editable,
    check_project_exists,
    check_project_has_no_investments,
)

router = APIRouter()


@router.get('/', response_model=list[CharityProjectDB])
async def get_all_charity_projects(
    session: AsyncSession = Depends(get_async_session),
):
    """Получить список всех целевых проектов.

    Доступно анонимным и авторизованным пользователям.
    Возвращает как открытые, так и закрытые проекты.
    """
    return await charity_project_crud.get_all(session)


@router.post(
    '/',
    response_model=CharityProjectDB,
    dependencies=[Depends(current_superuser)],
)
async def create_charity_project(
    project_data: CharityProjectCreate,
    session: AsyncSession = Depends(get_async_session),
):
    """Создать новый целевой проект.

    Доступно только суперпользователю. Название проекта должно быть
    уникальным. Если в системе есть свободные средства из пожертвований,
    они автоматически инвестируются в новый проект.
    """
    await check_name_unique(project_data.name, session)

    new_project = await charity_project_crud.create(project_data, session)

    free_donations = await donation_crud.get_not_fully_invested(session)
    modified = invest(new_project, free_donations)
    session.add_all(modified)

    await session.commit()
    await session.refresh(new_project)
    return new_project


@router.patch(
    '/{project_id}',
    response_model=CharityProjectDB,
    dependencies=[Depends(current_superuser)],
)
async def update_charity_project(
    project_id: int,
    project_data: CharityProjectUpdate,
    session: AsyncSession = Depends(get_async_session),
):
    """Обновить целевой проект.

    Доступно только суперпользователю. Ограничения:
    - нельзя задать название, совпадающее с другим проектом;
    - требуемая сумма не может быть меньше уже внесённой;
    - закрытый проект редактировать нельзя.
    """
    project = check_project_exists(
        await charity_project_crud.get(project_id, session)
    )
    check_project_editable(project)

    update_data = project_data.model_dump(exclude_unset=True)

    if 'name' in update_data and update_data['name'] != project.name:
        await check_name_unique(
            update_data['name'], session, exclude_id=project.id
        )

    if 'full_amount' in update_data:
        check_full_amount_ge_invested(update_data['full_amount'], project)

    for key, value in update_data.items():
        setattr(project, key, value)

    if project.invested_amount >= project.full_amount:
        project.fully_invested = True
        project.close_date = utcnow()

    return await charity_project_crud.save(project, session)


@router.delete(
    '/{project_id}',
    response_model=CharityProjectDB,
    dependencies=[Depends(current_superuser)],
)
async def delete_charity_project(
    project_id: int,
    session: AsyncSession = Depends(get_async_session),
):
    """Удалить целевой проект.

    Доступно только суперпользователю. Нельзя удалить проект,
    в который уже внесены средства.
    """
    project = check_project_exists(
        await charity_project_crud.get(project_id, session)
    )
    check_project_has_no_investments(project)

    snapshot = CharityProjectDB.model_validate(project)
    await charity_project_crud.remove(project, session)
    return snapshot
