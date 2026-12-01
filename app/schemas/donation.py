"""Pydantic-схемы пожертвования."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, PositiveInt


class DonationCreate(BaseModel):
    """Тело POST /donation/: user_id берётся из токена, не из тела."""

    model_config = ConfigDict(extra='forbid')

    full_amount: PositiveInt
    comment: Optional[str] = None


class DonationDB(BaseModel):
    """Публичный ответ: только 4 поля, без информации об инвестировании."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    full_amount: int
    comment: Optional[str] = None
    create_date: datetime


class DonationFullInfoDB(DonationDB):
    """Полный ответ для суперпользователя: все поля модели."""

    model_config = ConfigDict(from_attributes=True)

    invested_amount: int
    fully_invested: bool
    close_date: Optional[datetime] = None
    user_id: int
