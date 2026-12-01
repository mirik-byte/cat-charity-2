"""Доменные исключения приложения.

Базовый класс AppError ловит глобальный exception_handler в app/main.py
и превращает в HTTP-ответ {"detail": "..."} с нужным status_code.
"""
from http import HTTPStatus


class AppError(Exception):
    """Базовое доменное исключение.

    status_code и detail задаются на уровне класса; в конкретном
    месте можно переопределить detail, передав его в конструктор.
    """

    status_code: int = HTTPStatus.INTERNAL_SERVER_ERROR
    detail: str = 'Internal server error'

    def __init__(self, detail: str | None = None) -> None:
        if detail is not None:
            self.detail = detail
        super().__init__(self.detail)


class NotFoundError(AppError):
    status_code = HTTPStatus.NOT_FOUND
    detail = 'Not found'


class ConflictError(AppError):
    status_code = HTTPStatus.BAD_REQUEST


class BadRequestError(AppError):
    status_code = HTTPStatus.BAD_REQUEST


# --- Доменные исключения QRKot ---

class ProjectNotFound(NotFoundError):
    detail = 'Проект не найден!'


class ProjectNameTaken(ConflictError):
    detail = 'Проект с таким именем уже существует!'


class ProjectClosedForEdit(BadRequestError):
    detail = 'Закрытый проект нельзя редактировать!'


class FullAmountBelowInvested(BadRequestError):
    detail = (
        'Нельзя установить значение full_amount '
        'меньше уже вложенной суммы.'
    )


class ProjectHasInvestments(BadRequestError):
    detail = 'В проект были внесены средства, не подлежит удалению!'
