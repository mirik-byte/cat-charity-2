"""Базовый CRUD-класс: общие операции для ORM-моделей."""
from typing import Generic, Type, TypeVar

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import Base

ModelType = TypeVar('ModelType', bound=Base)


class CRUDBase(Generic[ModelType]):
    """Обёртка над сессией: чтение, создание, сохранение, удаление."""

    def __init__(self, model: Type[ModelType]) -> None:
        self.model = model

    async def get(
        self, obj_id: int, session: AsyncSession
    ) -> ModelType | None:
        result = await session.execute(
            select(self.model).where(self.model.id == obj_id)
        )
        return result.scalars().first()

    async def get_all(self, session: AsyncSession) -> list[ModelType]:
        result = await session.execute(
            select(self.model).order_by(self.model.id)
        )
        return list(result.scalars().all())

    async def get_not_fully_invested(
        self, session: AsyncSession
    ) -> list[ModelType]:
        """Незавершённые объекты (fully_invested=False) в порядке FIFO."""
        result = await session.execute(
            select(self.model)
            .where(self.model.fully_invested.is_(False))
            .order_by(self.model.create_date, self.model.id)
        )
        return list(result.scalars().all())

    async def create(self, obj_in, session: AsyncSession) -> ModelType:
        obj = self.model(**obj_in.model_dump())
        session.add(obj)
        await session.flush()
        return obj

    async def save(
        self, db_obj: ModelType, session: AsyncSession
    ) -> ModelType:
        session.add(db_obj)
        await session.commit()
        await session.refresh(db_obj)
        return db_obj

    async def remove(
        self, db_obj: ModelType, session: AsyncSession
    ) -> ModelType:
        await session.delete(db_obj)
        await session.commit()
        return db_obj
