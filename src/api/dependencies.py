import os
from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from src.errors import AdminRequiredError
from src.infrastructure.auth import Argon2PasswordHasher, JWTService
from src.infrastructure.db import get_session
from src.infrastructure.repositories import (
    BookingRepository,
    HotelRepository,
    RoomRepository,
    UserRepository,
)
from src.interfaces.auth import TokenService
from src.schemas import AuthUser
from src.services.auth import AuthService
from src.services.booking import BookingService
from src.services.hotel import HotelService
from src.services.room import RoomService
from src.services.user import UserService

bearer = HTTPBearer(bearerFormat='JWT')
password_hasher = Argon2PasswordHasher()
DBSession = Annotated[AsyncSession, Depends(get_session, scope='function')]


def get_auth_service(session: DBSession, tokens: Tokens) -> AuthService:
    return AuthService(UserRepository(session), password_hasher, tokens)


def get_user_service(session: DBSession) -> UserService:
    return UserService(UserRepository(session), password_hasher)


def get_hotel_service(session: DBSession) -> HotelService:
    return HotelService(HotelRepository(session))


def get_room_service(session: DBSession) -> RoomService:
    return RoomService(RoomRepository(session))


def get_booking_service(session: DBSession) -> BookingService:
    return BookingService(BookingRepository(session), RoomRepository(session))


def get_token_service() -> TokenService:
    return JWTService(os.environ['JWT_SECRET'])


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer)],
    tokens: Tokens,
) -> AuthUser:
    """Получение id пользователя из jwt"""
    user_id = tokens.verify_access_token(credentials.credentials)

    return AuthUser(id=user_id)


async def require_admin(user: CurrentUser, users: Users) -> None:
    """Проверяем роль только на эндпоинтах для администраторов"""
    profile = await users.get_user(user.id)
    if profile.role != 'admin':
        raise AdminRequiredError


CurrentUser = Annotated[AuthUser, Depends(get_current_user)]
Auth = Annotated[AuthService, Depends(get_auth_service, scope='function')]
Users = Annotated[UserService, Depends(get_user_service, scope='function')]
Hotels = Annotated[HotelService, Depends(get_hotel_service, scope='function')]
Rooms = Annotated[RoomService, Depends(get_room_service, scope='function')]
Bookings = Annotated[
    BookingService, Depends(get_booking_service, scope='function')
]
Tokens = Annotated[TokenService, Depends(get_token_service)]
