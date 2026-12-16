from fastapi import Request, status
from fastapi.responses import JSONResponse

from src.errors import (
    AdminRequiredError,
    BookingNotFoundError,
    CityNotFoundError,
    EmailAlreadyRegisteredError,
    HotelHasRoomsError,
    HotelNotFoundError,
    InvalidBookingStatusError,
    InvalidCredentialsError,
    InvalidCurrentPasswordError,
    InvalidTokenError,
    RoomAlreadyExistsError,
    RoomHasBookingsError,
    RoomNotFoundError,
    RoomUnavailableError,
    UserNotFoundError,
)

ERROR_STATUS: dict[type[Exception], int] = {
    AdminRequiredError: status.HTTP_403_FORBIDDEN,
    BookingNotFoundError: status.HTTP_404_NOT_FOUND,
    InvalidBookingStatusError: status.HTTP_409_CONFLICT,
    RoomUnavailableError: status.HTTP_409_CONFLICT,
    CityNotFoundError: status.HTTP_404_NOT_FOUND,
    HotelNotFoundError: status.HTTP_404_NOT_FOUND,
    RoomNotFoundError: status.HTTP_404_NOT_FOUND,
    RoomAlreadyExistsError: status.HTTP_409_CONFLICT,
    HotelHasRoomsError: status.HTTP_409_CONFLICT,
    RoomHasBookingsError: status.HTTP_409_CONFLICT,
    EmailAlreadyRegisteredError: status.HTTP_409_CONFLICT,
    InvalidCredentialsError: status.HTTP_401_UNAUTHORIZED,
    InvalidCurrentPasswordError: status.HTTP_400_BAD_REQUEST,
    InvalidTokenError: status.HTTP_401_UNAUTHORIZED,
    UserNotFoundError: status.HTTP_401_UNAUTHORIZED,
}


async def handle_application_error(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    status_code = ERROR_STATUS[type(exc)]

    headers = None
    if status_code == status.HTTP_401_UNAUTHORIZED:
        headers = {'WWW-Authenticate': 'Bearer'}

    return JSONResponse(
        status_code=status_code,
        content={'detail': str(exc)},
        headers=headers,
    )
