from fastapi import Request, status
from fastapi.responses import JSONResponse

from src.errors import (
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
    InvalidCurrentPasswordError,
    InvalidTokenError,
    UserNotFoundError,
)

ERROR_STATUS: dict[type[Exception], int] = {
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
