from fastapi import APIRouter, status

from src.api.dependencies import Auth
from src.schemas import (
    LoginRequest,
    RefreshTokenRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)

router = APIRouter(prefix='/auth', tags=['Аутентификация'])


@router.post(
    '/register',
    status_code=status.HTTP_201_CREATED,
    summary='Зарегистрироваться',
)
async def register(
    data: RegisterRequest,
    auth_service: Auth,
) -> UserResponse:
    """Создаёт учётную запись по email и паролю."""
    user = await auth_service.register(data)

    return UserResponse.model_validate(user, from_attributes=True)


@router.post('/login', summary='Войти и получить токены')
async def login(data: LoginRequest, auth_service: Auth) -> TokenResponse:
    """Возвращает access-токен и refresh-токен."""
    return await auth_service.login(data)


@router.post(
    '/logout',
    status_code=status.HTTP_204_NO_CONTENT,
    summary='Выйти из аккаунта',
)
async def logout(data: RefreshTokenRequest, auth_service: Auth) -> None:
    """Проверяет refresh-токен и при успехе возвращает 204."""
    await auth_service.logout(data.refresh_token)


@router.post('/refresh', summary='Обновить токены')
async def refresh(
    data: RefreshTokenRequest,
    auth_service: Auth,
) -> TokenResponse:
    """Выдаёт пару токенов по действующему refresh-токену."""
    return await auth_service.refresh(data.refresh_token)
