from fastapi import APIRouter, status

from src.api.dependencies import CurrentUser, Users
from src.schemas import ChangePasswordRequest, UserResponse

router = APIRouter(prefix='/users', tags=['Профиль'])


@router.get('/me', summary='Получить свой профиль')
async def get_me(user: CurrentUser, user_service: Users) -> UserResponse:
    """Возвращает ID, email, имя и фамилию текущего пользователя."""
    profile = await user_service.get_user(user.id)
    return UserResponse.model_validate(profile, from_attributes=True)


@router.patch(
    '/password',
    status_code=status.HTTP_204_NO_CONTENT,
    summary='Изменить пароль',
)
async def change_password(
    data: ChangePasswordRequest,
    user: CurrentUser,
    user_service: Users,
) -> None:
    """Проверяет текущий пароль и сохраняет новый."""
    await user_service.change_password(
        user.id, data.current_password, data.new_password
    )
