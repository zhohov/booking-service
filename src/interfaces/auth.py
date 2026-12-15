from abc import ABC, abstractmethod


class TokenService(ABC):
    """
    Интерфейс сервиса для работы с токенами
    Выдача access, refresh и их обновление
    """

    @abstractmethod
    def create_access_token(self, user_id: int) -> str:
        raise NotImplementedError

    @abstractmethod
    def create_refresh_token(self, user_id: int) -> str:
        raise NotImplementedError

    @abstractmethod
    def verify_access_token(self, token: str) -> int:
        raise NotImplementedError

    @abstractmethod
    def verify_refresh_token(self, token: str) -> int:
        raise NotImplementedError


class PasswordHasher(ABC):
    """
    Интерфейс сервиса для работы с хэшированием пароля
    """

    @abstractmethod
    async def hash(self, password: str) -> str:
        raise NotImplementedError

    @abstractmethod
    async def verify(self, password: str, password_hash: str) -> bool:
        raise NotImplementedError
