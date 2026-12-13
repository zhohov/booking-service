from fastapi import APIRouter, status

from src.api.dependencies import Auth
from src.schemas import (
    LoginRequest,
    RefreshTokenRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)

router = APIRouter(prefix='/auth', tags=['auth'])


@router.post('/register', status_code=status.HTTP_201_CREATED)
async def register(
    data: RegisterRequest,
    auth_service: Auth,
) -> UserResponse:
    user = await auth_service.register(data)

    return UserResponse.model_validate(user, from_attributes=True)


@router.post('/login')
async def login(data: LoginRequest, auth_service: Auth) -> TokenResponse:
    return await auth_service.login(data)


@router.post('/logout', status_code=status.HTTP_204_NO_CONTENT)
async def logout(data: RefreshTokenRequest, auth_service: Auth) -> None:
    await auth_service.logout(data.refresh_token)


@router.post('/refresh')
async def refresh(
    data: RefreshTokenRequest,
    auth_service: Auth,
) -> TokenResponse:
    return await auth_service.refresh(data.refresh_token)
