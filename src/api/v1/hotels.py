from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from pydantic import PositiveInt

from src.api.dependencies import Hotels, require_admin
from src.schemas import (
    HotelCreateRequest,
    HotelFilters,
    HotelResponse,
    HotelUpdateRequest,
)

router = APIRouter(prefix='/hotels', tags=['hotels'])


@router.get('')
async def get_hotels(
    hotel_service: Hotels,
    filters: Annotated[HotelFilters, Query()],
) -> list[HotelResponse]:
    hotels = await hotel_service.get_hotels(filters)
    return [HotelResponse.model_validate(hotel) for hotel in hotels]


@router.get('/{hotel_id}')
async def get_hotel(
    hotel_id: PositiveInt, hotel_service: Hotels
) -> HotelResponse:
    hotel = await hotel_service.get_hotel(hotel_id)
    return HotelResponse.model_validate(hotel)


@router.post(
    '',
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
async def create_hotel(
    data: HotelCreateRequest, hotel_service: Hotels
) -> HotelResponse:
    hotel = await hotel_service.create_hotel(data)
    return HotelResponse.model_validate(hotel)


@router.patch('/{hotel_id}', dependencies=[Depends(require_admin)])
async def update_hotel(
    hotel_id: PositiveInt,
    data: HotelUpdateRequest,
    hotel_service: Hotels,
) -> HotelResponse:
    hotel = await hotel_service.update_hotel(hotel_id, data)
    return HotelResponse.model_validate(hotel)


@router.delete(
    '/{hotel_id}',
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
async def delete_hotel(hotel_id: PositiveInt, hotel_service: Hotels) -> None:
    await hotel_service.delete_hotel(hotel_id)
