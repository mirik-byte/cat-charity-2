"""Модель пользователя на базе FastAPI Users (int ID)."""
from typing import TYPE_CHECKING

from fastapi_users_db_sqlalchemy import SQLAlchemyBaseUserTable
from sqlalchemy import Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base

if TYPE_CHECKING:
    from app.models.donation import Donation


class User(SQLAlchemyBaseUserTable[int], Base):
    """Пользователь QRKot.

    SQLAlchemyBaseUserTable[int] в fastapi-users-db-sqlalchemy 6.x
    не объявляет id как mapped column (generic только для типизации),
    поэтому id объявляем явно. Базовая модель не меняется.
    """

    __tablename__ = 'user'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    donations: Mapped[list['Donation']] = relationship(
        'Donation', back_populates='user'
    )
