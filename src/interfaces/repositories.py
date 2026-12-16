from abc import ABC, abstractmethod
from datetime import date
from typing import Optional

from src.models import Booking, Hotel, Room, User
from src.schemas import BookingFilters, HotelFilters, RoomFilters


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
    async def get_for_update(self, room_id: int) -> Optional[Room]:
        """Блокирует строку номера до завершения транзакции."""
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


class AbstractBookingRepository(ABC):
    """
    Интерфейс репозитория бронирований
    """

    @abstractmethod
    async def get_by_id(
        self,
        booking_id: int,
        *,
        user_id: Optional[int],
        for_update: bool = False,
    ) -> Optional[Booking]:
        """При user_id=None ищет бронь без фильтра по владельцу"""
        raise NotImplementedError

    @abstractmethod
    async def get_list(
        self, filters: BookingFilters, *, user_id: Optional[int]
    ) -> list[Booking]:
        """При user_id=None учитывает брони всех пользователей"""
        raise NotImplementedError

    @abstractmethod
    async def has_overlap(
        self,
        room_id: int,
        check_in: date,
        check_out: date,
        *,
        exclude_booking_id: Optional[int] = None,
    ) -> bool:
        """Проверяет наличие пересекающихся бронирований"""
        raise NotImplementedError

    @abstractmethod
    async def save(self, booking: Booking) -> None:
        raise NotImplementedError

    @abstractmethod
    async def delete(self, booking_id: int, *, user_id: int) -> bool:
        """Удаляет только отменённую бронь указанного пользователя."""
        raise NotImplementedError
