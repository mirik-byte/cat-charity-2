# QRKot — сервис поддержки котиков

Бэкенд-приложение для вымышленного Благотворительного фонда поддержки
котиков: приём пожертвований и распределение их по целевым проектам.

## Возможности

- Регистрация и аутентификация пользователей (FastAPI Users, JWT + Bearer).
- Просмотр целевых проектов (открытых и закрытых) — всем без исключения.
- Создание пожертвований — только зарегистрированным пользователям.
- Автоматическое распределение средств по открытым проектам (FIFO).
- Роли: суперпользователь (CRUD проектов, все донаты), обычный
  пользователь (только свои донаты, 4 поля).

## Стек

- Python 3.11+
- FastAPI — HTTP-слой
- SQLAlchemy 2.x (async) — ORM
- Alembic — миграции
- Pydantic v2 + pydantic-settings — схемы и настройки
- FastAPI Users — JWT + Bearer
- SQLite (aiosqlite) — БД по умолчанию
- pytest, flake8, pre-commit — тесты и линтеры

## Развёртывание

1. Клонировать репозиторий:
   ```
   git clone https://github.com/mirik-byte/cat-charity-2.git
   cd cat-charity-2
   ```
2. Создать и активировать venv:
   - Windows: `python -m venv venv; .\venv\Scripts\Activate.ps1`
   - Linux/macOS: `python3 -m venv venv; source venv/bin/activate`
3. Установить зависимости: `python -m pip install -r requirements-dev.txt`
4. Настроить `.env`: `Copy-Item .env.example .env`.
   Переменные: `APP_TITLE`, `APP_DESCRIPTION`, `DATABASE_URL`, `SECRET_KEY`.
   `SECRET_KEY` для прода: `python -c "import secrets; print(secrets.token_hex(32))"`.
5. Применить миграции: `python -m alembic upgrade head`
6. Запустить: `python -m uvicorn app.main:app --reload`
7. Swagger: http://localhost:8000/docs

## Тесты

```powershell
python -m pytest -q
```

## Автор

- Mirik Byte — https://github.com/mirik-byte
