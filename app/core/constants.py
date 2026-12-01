"""Константы проекта: длины полей, лимиты, имена файлов."""
from http import HTTPStatus

# --- CharityProject ---
NAME_MIN_LENGTH = 5
NAME_MAX_LENGTH = 100
DESCRIPTION_MIN_LENGTH = 10

# --- Донат (пожертвование) ---
# Ограничений на длину comment в ТЗ нет; оставлено Text без ограничений.

# --- База данных ---
# Бизнес-имя файла: "база данных кошачьего фонда".
# Технический стек (fastapi, sqlalchemy) в имени не отражаем.
DB_FILENAME = 'cat_charity.db'
DATABASE_URL_DEFAULT = f'sqlite+aiosqlite:///./{DB_FILENAME}'

# --- HTTP ---
HTTP_404_NOT_FOUND = HTTPStatus.NOT_FOUND
HTTP_400_BAD_REQUEST = HTTPStatus.BAD_REQUEST
