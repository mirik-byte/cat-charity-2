from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.endpoints import charity_project, donation
from app.core.config import settings
from app.core.exceptions import AppError
from app.core.user import auth_backend, fastapi_users
from app.models import CharityProject, Donation, User  # noqa: F401
from app.schemas.user import UserCreate, UserRead, UserUpdate

app = FastAPI(
    title=settings.app_title,
    description=settings.app_description,
)


@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    """Единая точка превращения доменных исключений в HTTP-ответы."""
    return JSONResponse(
        status_code=exc.status_code,
        content={'detail': exc.detail},
    )


# --- FastAPI Users: auth (JWT), register, users (без delete_user) ---
app.include_router(
    fastapi_users.get_auth_router(auth_backend),
    prefix='/auth/jwt',
    tags=['auth'],
)
app.include_router(
    fastapi_users.get_register_router(UserRead, UserCreate),
    prefix='/auth',
    tags=['auth'],
)
users_router = fastapi_users.get_users_router(UserRead, UserUpdate)
# ТЗ: эндпоинт удаления пользователя отключён. В FastAPI Users v13 имена
# роутов namespaced (`users:user_delete`), фильтр по имени хрупкий -
# фильтруем по HTTP-методу: убираем DELETE, оставляем GET/PATCH.
users_router.routes = [
    route for route in users_router.routes
    if not (getattr(route, 'methods', None) and 'DELETE' in route.methods)
]
app.include_router(
    users_router,
    prefix='/users',
    tags=['users'],
)

# --- Бизнес-эндпоинты ---
app.include_router(
    charity_project.router,
    prefix='/charity_project',
    tags=['charity_projects'],
)
app.include_router(
    donation.router,
    prefix='/donation',
    tags=['donations'],
)
