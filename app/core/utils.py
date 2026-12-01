"""Утилиты приложения."""
from datetime import datetime, timezone


def utcnow() -> datetime:
    """Текущее время в UTC, naive.

    Возвращает naive datetime в UTC (без tzinfo) для хранения в
    DateTime-колонках SQLite, которые не поддерживают timezone.

    Заменяет datetime.now() (local time сервера) и deprecated
    datetime.utcnow(). Используйте везде, где нужно "сейчас".
    """
    return datetime.now(timezone.utc).replace(tzinfo=None)
