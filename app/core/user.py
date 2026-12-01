"""FastAPI Users: JWT + Bearer, int ID, роли через DI-зависимости."""
from fastapi import Depends
from fastapi_users import FastAPIUsers, exceptions
from fastapi_users.authentication import (
    AuthenticationBackend,
    BearerTransport,
    JWTStrategy,
)
from fastapi_users.manager import BaseUserManager, IntegerIDMixin
from fastapi_users_db_sqlalchemy import SQLAlchemyUserDatabase
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.constants import (
    AUTH_BACKEND_NAME,
    BEARER_TOKEN_URL,
    JWT_LIFETIME_SECONDS,
    MIN_PASSWORD_LENGTH,
)
from app.core.db import get_async_session
from app.models.user import User
from app.schemas.user import UserCreate


def get_jwt_strategy() -> JWTStrategy:
    return JWTStrategy(
        secret=settings.secret_key,
        lifetime_seconds=JWT_LIFETIME_SECONDS,
    )


bearer_transport = BearerTransport(tokenUrl=BEARER_TOKEN_URL)

auth_backend = AuthenticationBackend(
    name=AUTH_BACKEND_NAME,
    transport=bearer_transport,
    get_strategy=get_jwt_strategy,
)


async def get_user_db(
    session: AsyncSession = Depends(get_async_session),
):
    yield SQLAlchemyUserDatabase(session, User)


class UserManager(IntegerIDMixin, BaseUserManager[User, int]):
    reset_password_token_secret = settings.secret_key
    verification_token_secret = settings.secret_key

    async def validate_password(
        self, password: str, user: UserCreate | User
    ) -> None:
        if len(password) < MIN_PASSWORD_LENGTH:
            raise exceptions.InvalidPasswordException(
                reason=(
                    f'Пароль должен содержать минимум '
                    f'{MIN_PASSWORD_LENGTH} символа'
                )
            )

    async def on_after_register(self, user: User, request=None):
        pass


async def get_user_manager(user_db=Depends(get_user_db)):
    yield UserManager(user_db)


fastapi_users = FastAPIUsers[User, int](
    get_user_manager,
    [auth_backend],
)

current_user = fastapi_users.current_user(active=True)
current_superuser = fastapi_users.current_user(active=True, superuser=True)
