from fastapi import APIRouter, HTTPException, status

from src.api.dependencies import DBSession
from src.auth.password import Argon2PasswordHasher
from src.repositories.user import UserRepository
from src.schemas.auth import RegisterRequest, UserResponse
from src.services.auth import AuthService, EmailAlreadyRegisteredError

router = APIRouter(prefix='/auth', tags=['auth'])
password_hasher = Argon2PasswordHasher()


@router.post('/register', status_code=status.HTTP_201_CREATED)
async def register(
    data: RegisterRequest,
    session: DBSession,
) -> UserResponse:
    service = AuthService(UserRepository(session), password_hasher)

    try:
        async with session.begin():
            user = await service.register(data)
    except EmailAlreadyRegisteredError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Email уже зарегистрирован',
        ) from exc

    return UserResponse.model_validate(user, from_attributes=True)
