from abc import ABC, abstractmethod
from typing import Optional

from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.sqlstate import SQLState
from src.errors import (
    HotelNotFoundError,
    RoomAlreadyExistsError,
    RoomHasBookingsError,
)
from src.models import Booking, Hotel, Room
from src.models.booking import BookingStatus
from src.schemas import RoomFilters


class AbstractRoomRepository(ABC):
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


class RoomRepository(AbstractRoomRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, room_id: int) -> Optional[Room]:
        return await self.session.get(Room, room_id)

    async def get_list(self, filters: RoomFilters) -> list[Room]:
        query = select(Room)

        if filters.hotel_id is not None:
            query = query.where(Room.hotel_id == filters.hotel_id)
        if filters.city_id is not None:
            query = query.join(Hotel).where(Hotel.city_id == filters.city_id)
        if filters.min_price is not None:
            query = query.where(Room.price_per_night >= filters.min_price)
        if filters.max_price is not None:
            query = query.where(Room.price_per_night <= filters.max_price)

        if filters.check_in is not None and filters.check_out is not None:
            # В день выезда предыдущего гостя уже можно заселяться
            occupied = (
                select(Booking.id)
                .where(
                    Booking.room_id == Room.id,
                    Booking.status.in_(
                        [BookingStatus.PENDING, BookingStatus.CONFIRMED]
                    ),
                    Booking.check_in < filters.check_out,
                    Booking.check_out > filters.check_in,
                )
                .exists()
            )
            query = query.where(~occupied)

        query = (
            query.order_by(Room.id).limit(filters.limit).offset(filters.offset)
        )
        result = await self.session.scalars(query)
        return list(result)

    async def save(self, room: Room) -> None:
        self.session.add(room)
        try:
            await self.session.flush()
        except IntegrityError as e:
            if e.orig.sqlstate == SQLState.FOREIGN_KEY_VIOLATION:
                raise HotelNotFoundError from e
            if e.orig.sqlstate == SQLState.UNIQUE_VIOLATION:
                raise RoomAlreadyExistsError from e
            raise

    async def delete(self, room_id: int) -> bool:
        query = delete(Room).where(Room.id == room_id).returning(Room.id)
        try:
            return await self.session.scalar(query) is not None
        except IntegrityError as e:
            if e.orig.sqlstate == SQLState.FOREIGN_KEY_VIOLATION:
                raise RoomHasBookingsError from e
            raise
