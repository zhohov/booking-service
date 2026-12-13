from src.auth.jwt import TokenService
from src.auth.password import PasswordHasher
from src.errors import EmailAlreadyRegisteredError, InvalidCredentialsError
from src.models import User
from src.repositories.user import AbstractUserRepository
from src.schemas import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
)


class AuthService:
    """
    Сервис аутентификации и авторизации
    """

    def __init__(
        self,
        users: AbstractUserRepository,
        password_hasher: PasswordHasher,
        tokens: TokenService,
    ) -> None:
        self.users = users
        self.password_hasher = password_hasher
        self.tokens = tokens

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
        user = await self.users.get_by_email(data.email.lower())
        if user is None or not await self.password_hasher.verify(
            data.password, user.password_hash
        ):
            raise InvalidCredentialsError

        return self._issue_tokens(user.id)

    async def logout(self, refresh_token: str) -> None:
        self.tokens.verify_refresh_token(refresh_token)

    async def refresh(self, refresh_token: str) -> TokenResponse:
        user_id = self.tokens.verify_refresh_token(refresh_token)
        return self._issue_tokens(user_id)

    def _issue_tokens(self, user_id: int) -> TokenResponse:
        return TokenResponse(
            access_token=self.tokens.create_access_token(user_id),
            refresh_token=self.tokens.create_refresh_token(user_id),
        )
