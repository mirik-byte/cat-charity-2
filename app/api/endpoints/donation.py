"""Эндпоинты пожертвований."""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_async_session
from app.core.user import current_superuser, current_user
from app.crud.charity_project import charity_project_crud
from app.crud.donation import donation_crud
from app.models.user import User
from app.schemas.donation import (
    DonationCreate,
    DonationDB,
    DonationFullInfoDB,
)
from app.services.investment import invest

router = APIRouter()


@router.get(
    '/',
    response_model=list[DonationFullInfoDB],
    dependencies=[Depends(current_superuser)],
)
async def get_all_donations(
    session: AsyncSession = Depends(get_async_session),
):
    """Все пожертвования — только суперпользователю.

    Возвращает все поля модели, включая информацию об инвестировании.
    """
    return await donation_crud.get_all(session)


@router.post(
    '/',
    response_model=DonationDB,
    response_model_exclude_none=True,
)
async def create_donation(
    donation_data: DonationCreate,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
):
    """Внести пожертвование от имени текущего пользователя.

    Доступно только зарегистрированным пользователям. `user_id`
    берётся из JWT-токена. После создания пожертвования его средства
    автоматически распределяются по открытым целевым проектам.
    """
    new_donation = await donation_crud.create(
        donation_data, session, user_id=user.id
    )

    open_projects = await charity_project_crud.get_not_fully_invested(
        session
    )
    modified = invest(new_donation, open_projects)
    session.add_all(modified)

    await session.commit()
    await session.refresh(new_donation)
    return new_donation


@router.get(
    '/my',
    response_model=list[DonationDB],
    response_model_exclude_none=True,
)
async def get_my_donations(
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_user),
):
    """Свои пожертвования: только 4 поля, без данных об инвестировании.

    Доступно только зарегистрированным пользователям.
    """
    return await donation_crud.get_by_user(user.id, session)
