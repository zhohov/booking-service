from fastapi import APIRouter, status

from src.api.dependencies import CurrentUser, Users
from src.schemas import ChangePasswordRequest, UserResponse

router = APIRouter(prefix='/users', tags=['users'])


@router.get('/me')
async def get_me(user: CurrentUser, user_service: Users) -> UserResponse:
    profile = await user_service.get_user(user.id)
    return UserResponse.model_validate(profile, from_attributes=True)


@router.patch('/password', status_code=status.HTTP_204_NO_CONTENT)
async def change_password(
    data: ChangePasswordRequest,
    user: CurrentUser,
    user_service: Users,
) -> None:
    await user_service.change_password(
        user.id, data.current_password, data.new_password
    )
