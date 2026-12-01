"""Модель пожертвования."""
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import InvestmentBase

if TYPE_CHECKING:
    from app.models.user import User


class Donation(InvestmentBase):
    __tablename__ = 'donation'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey('user.id'), nullable=False
    )
    user: Mapped['User'] = relationship(
        'User', back_populates='donations'
    )

    def __repr__(self) -> str:
        return (
            f'<Donation(id={self.id}, '
            f'full_amount={self.full_amount}, '
            f'invested_amount={self.invested_amount}, '
            f'fully_invested={self.fully_invested})>'
        )
