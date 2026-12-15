from src.errors import HotelNotFoundError
from src.interfaces.repositories import AbstractHotelRepository
from src.models import Hotel
from src.schemas import HotelCreateRequest, HotelFilters, HotelUpdateRequest


class HotelService:
    def __init__(self, hotels: AbstractHotelRepository) -> None:
        self.hotels = hotels

    async def get_hotel(self, hotel_id: int) -> Hotel:
        hotel = await self.hotels.get_by_id(hotel_id)
        if hotel is None:
            raise HotelNotFoundError
        return hotel

    async def get_hotels(self, filters: HotelFilters) -> list[Hotel]:
        return await self.hotels.get_list(filters)

    async def create_hotel(self, data: HotelCreateRequest) -> Hotel:
        hotel = Hotel(**data.model_dump())
        await self.hotels.save(hotel)
        return hotel

    async def update_hotel(
        self, hotel_id: int, data: HotelUpdateRequest
    ) -> Hotel:
        hotel = await self.get_hotel(hotel_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(hotel, field, value)
        await self.hotels.save(hotel)
        return hotel

    async def delete_hotel(self, hotel_id: int) -> None:
        if not await self.hotels.delete(hotel_id):
            raise HotelNotFoundError
