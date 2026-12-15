from abc import ABC, abstractmethod
from typing import Optional

from src.models import Hotel, Room, User
from src.schemas import HotelFilters, RoomFilters


class AbstractUserRepository(ABC):
    """
    Интерфейс репозитория для пользователей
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


class AbstractHotelRepository(ABC):
    """
    Интерфейс репозитория отелей
    """

    @abstractmethod
    async def get_by_id(self, hotel_id: int) -> Optional[Hotel]:
        raise NotImplementedError

    @abstractmethod
    async def get_list(self, filters: HotelFilters) -> list[Hotel]:
        raise NotImplementedError

    @abstractmethod
    async def save(self, hotel: Hotel) -> None:
        raise NotImplementedError

    @abstractmethod
    async def delete(self, hotel_id: int) -> bool:
        raise NotImplementedError


class AbstractRoomRepository(ABC):
    """
    Интерфейс репозитория номеров
    """

    @abstractmethod
    async def get_by_id(self, room_id: int) -> Optional[Room]:
        raise NotImplementedError

    @abstractmethod
    async def get_list(self, filters: RoomFilters) -> list[Room]:
        raise NotImplementedError

    @abstractmethod
    async def save(self, room: Room) -> None:
        raise NotImplementedError

    @abstractmethod
    async def delete(self, room_id: int) -> bool:
        raise NotImplementedError
