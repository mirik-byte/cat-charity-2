"""Pure-функции распределения инвестиций.

Никаких async, сессий и I/O: функции получают готовые ORM-объекты,
меняют их in-memory и возвращают список изменённых. Сохранение -
ответственность вызывающего кода (endpoints через session.add_all
и единый commit).
"""
from datetime import datetime

from app.core.utils import utcnow
from app.models.base import InvestmentBase
from app.models.charity_project import CharityProject
from app.models.donation import Donation


def _transfer(
    source: InvestmentBase,
    target: InvestmentBase,
    now: datetime,
) -> bool:
    """Перевести min(free(source), needed(target)) из source в target.

    Возвращает True, если объекты изменены (что-то переведено),
    иначе False.
    """
    free = source.full_amount - source.invested_amount
    needed = target.full_amount - target.invested_amount

    if free <= 0 or needed <= 0:
        return False

    to_invest = min(free, needed)
    source.invested_amount += to_invest
    target.invested_amount += to_invest

    if source.invested_amount >= source.full_amount:
        source.fully_invested = True
        source.close_date = now
    if target.invested_amount >= target.full_amount:
        target.fully_invested = True
        target.close_date = now

    return True


def invest(
    new_obj: InvestmentBase,
    existing_objects: list[InvestmentBase],
) -> list[InvestmentBase]:
    """Распределить средства между new_obj и existing_objects (FIFO).

    Роль new_obj определяется типом:
    - Donation (новый донат) - источник, existing_objects (проекты) -
      приёмники;
    - CharityProject (новый проект) - приёмник, existing_objects
      (донаты) - источники.

    Возвращает список изменённых объектов (включая new_obj).
    Вызывающий код обязан сделать session.add_all(modified) и
    session.commit().
    """
    modified: list[InvestmentBase] = [new_obj]
    now = utcnow()

    if isinstance(new_obj, Donation):
        for target in existing_objects:
            if new_obj.fully_invested:
                break
            if _transfer(new_obj, target, now):
                modified.append(target)
    elif isinstance(new_obj, CharityProject):
        for source in existing_objects:
            if new_obj.fully_invested:
                break
            if _transfer(source, new_obj, now):
                modified.append(source)
    else:
        raise TypeError(
            f'Ожидался Donation или CharityProject, '
            f'получен {type(new_obj).__name__}'
        )

    return modified
