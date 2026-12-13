from abc import ABC, abstractmethod
from typing import Optional

from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import User


class AbstractUserRepository(ABC):
    """
    Интерфейс репозитория для работы с пользователями
    """

    @abstractmethod
    async def create(
        self,
        *,
        email: str,
        first_name: str,
        last_name: str,
        password_hash: str,
    ) -> Optional[User]:
        raise NotImplementedError

    @abstractmethod
    async def get_by_id(self, user_id: int) -> Optional[User]:
        raise NotImplementedError

    @abstractmethod
    async def get_by_email(self, email: str) -> Optional[User]:
        raise NotImplementedError

    @abstractmethod
    async def update_password_hash(
        self, user_id: int, current_hash: str, new_hash: str
    ) -> bool:
        raise NotImplementedError


class UserRepository(AbstractUserRepository):
    """
    Реализация репозитория пользователей для SQLAlchemy
    """

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self,
        *,
        email: str,
        first_name: str,
        last_name: str,
        password_hash: str,
    ) -> Optional[User]:
        query = (
            insert(User)
            .values(
                email=email,
                first_name=first_name,
                last_name=last_name,
                password_hash=password_hash,
            )
            .on_conflict_do_nothing(index_elements=[User.email])
            .returning(User)
        )

        result = await self.session.scalars(query)
        return result.one_or_none()

    async def get_by_id(self, user_id: int) -> Optional[User]:
        return await self.session.get(User, user_id)

    async def get_by_email(self, email: str) -> Optional[User]:
        query = select(User).where(User.email == email.lower())
        result = await self.session.scalars(query)

        return result.one_or_none()

    async def update_password_hash(
        self, user_id: int, current_hash: str, new_hash: str
    ) -> bool:
        query = (
            update(User)
            .where(User.id == user_id, User.password_hash == current_hash)
            .values(password_hash=new_hash)
            .returning(User.id)
        )

        return await self.session.scalar(query) is not None
