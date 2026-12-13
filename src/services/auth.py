from src.auth.password import PasswordHasher
from src.models import User
from src.repositories.user import AbstractUserRepository
from src.schemas.auth import (
    ChangePasswordRequest,
    LoginRequest,
    RegisterRequest,
    TokenResponse,
)


class EmailAlreadyRegisteredError(Exception):
    pass


class AuthService:
    """
    Сервис аутентификации и авторизации
    """

    def __init__(
        self,
        users: AbstractUserRepository,
        password_hasher: PasswordHasher,
    ) -> None:
        self.users = users
        self.password_hasher = password_hasher

    async def register(self, data: RegisterRequest) -> User:
        """
        Регистрация пользователя
        EmailAlreadyRegisteredError при занятом email
        """

        password_hash = await self.password_hasher.hash(data.password)
        user = await self.users.create(
            email=data.email.lower(),
            first_name=data.first_name,
            last_name=data.last_name,
            password_hash=password_hash,
        )

        if user is None:
            raise EmailAlreadyRegisteredError

        return user

    async def login(self, data: LoginRequest) -> TokenResponse:
        raise NotImplementedError

    async def logout(self, refresh_token: str) -> None:
        raise NotImplementedError

    async def refresh(self, refresh_token: str) -> TokenResponse:
        raise NotImplementedError

    async def change_password(
        self,
        user_id: int,
        data: ChangePasswordRequest,
    ) -> None:
        raise NotImplementedError
