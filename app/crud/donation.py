"""CRUD для модели Donation."""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.donation import Donation


class CRUDDonation(CRUDBase[Donation]):
    """CRUD-операции по пожертвованиям."""

    async def create(
        self, obj_in, session: AsyncSession, user_id: int
    ) -> Donation:
        """Создать пожертвование от имени пользователя.

        user_id не приходит из тела запроса (DonationCreate extra='forbid'),
        а берётся из токена в эндпоинте.
        """
        obj = self.model(**obj_in.model_dump(), user_id=user_id)
        session.add(obj)
        await session.flush()
        return obj

    async def get_by_user(
        self, user_id: int, session: AsyncSession
    ) -> list[Donation]:
        """Все пожертвования конкретного пользователя."""
        result = await session.execute(
            select(Donation)
            .where(Donation.user_id == user_id)
            .order_by(Donation.id)
        )
        return list(result.scalars().all())


donation_crud = CRUDDonation(Donation)
