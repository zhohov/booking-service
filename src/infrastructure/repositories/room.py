from typing import Optional

from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.errors import (
    HotelNotFoundError,
    RoomAlreadyExistsError,
    RoomHasBookingsError,
)
from src.infrastructure.db import SQLState
from src.interfaces.repositories import AbstractRoomRepository
from src.models import Booking, Hotel, Room
from src.schemas import RoomFilters

from .booking import overlapping_bookings


class RoomRepository(AbstractRoomRepository):
    """
    Реализация репозитория номеров для SQLAlchemy
    """

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, room_id: int) -> Optional[Room]:
        return await self.session.get(Room, room_id)

    async def get_for_update(self, room_id: int) -> Optional[Room]:
        query = (
            select(Room)
            .where(Room.id == room_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        return await self.session.scalar(query)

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
            occupied = overlapping_bookings(
                filters.check_in, filters.check_out
            ).where(Booking.room_id == Room.id)
            query = query.where(~occupied.exists())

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
