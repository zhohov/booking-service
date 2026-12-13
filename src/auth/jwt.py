from abc import ABC, abstractmethod
from datetime import UTC, datetime, timedelta

import jwt


class InvalidTokenError(Exception):
    pass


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


class JWTService(TokenService):
    """
    Реализация сервиса для работы с JWT токенами
    """

    def __init__(
        self,
        secret: str,
        access_ttl: timedelta = timedelta(minutes=15),
        refresh_ttl: timedelta = timedelta(days=7),
    ) -> None:
        self.secret = secret
        self.access_ttl = access_ttl
        self.refresh_ttl = refresh_ttl

    def create_access_token(self, user_id: int) -> str:
        return self._create_token(user_id, 'access', self.access_ttl)

    def create_refresh_token(self, user_id: int) -> str:
        return self._create_token(user_id, 'refresh', self.refresh_ttl)

    def verify_access_token(self, token: str) -> int:
        return self._verify_token(token, 'access')

    def verify_refresh_token(self, token: str) -> int:
        return self._verify_token(token, 'refresh')

    def _create_token(
        self,
        user_id: int,
        token_type: str,
        ttl: timedelta,
    ) -> str:
        claims = {
            'sub': str(user_id),
            'exp': datetime.now(UTC) + ttl,
            'token_type': token_type,
        }

        return jwt.encode(
            claims,
            self.secret,
            algorithm='HS256',
        )

    def _verify_token(self, token: str, token_type: str) -> int:
        try:
            claims = jwt.decode(
                token,
                self.secret,
                algorithms=['HS256'],
                options={'require': ['sub', 'exp', 'token_type']},
            )
            user_id = int(claims['sub'])
        except (jwt.InvalidTokenError, ValueError) as e:
            raise InvalidTokenError from e

        if claims['token_type'] != token_type or user_id <= 0:
            raise InvalidTokenError

        return user_id
