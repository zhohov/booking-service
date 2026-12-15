from abc import ABC, abstractmethod
from typing import Optional

from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.sqlstate import SQLState
from src.errors import CityNotFoundError, HotelHasRoomsError
from src.models import Hotel
from src.schemas import HotelFilters


class AbstractHotelRepository(ABC):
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


class HotelRepository(AbstractHotelRepository):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, hotel_id: int) -> Optional[Hotel]:
        return await self.session.get(Hotel, hotel_id)

    async def get_list(self, filters: HotelFilters) -> list[Hotel]:
        query = select(Hotel)
        if filters.city_id is not None:
            query = query.where(Hotel.city_id == filters.city_id)

        query = (
            query.order_by(Hotel.id)
            .limit(filters.limit)
            .offset(filters.offset)
        )
        result = await self.session.scalars(query)
        return list(result)

    async def save(self, hotel: Hotel) -> None:
        self.session.add(hotel)
        try:
            await self.session.flush()
        except IntegrityError as e:
            if e.orig.sqlstate == SQLState.FOREIGN_KEY_VIOLATION:
                raise CityNotFoundError from e
            raise

    async def delete(self, hotel_id: int) -> bool:
        query = delete(Hotel).where(Hotel.id == hotel_id).returning(Hotel.id)
        try:
            return await self.session.scalar(query) is not None
        except IntegrityError as e:
            if e.orig.sqlstate == SQLState.FOREIGN_KEY_VIOLATION:
                raise HotelHasRoomsError from e
            raise
