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

router = APIRouter(prefix='/hotels', tags=['Отели'])


@router.get('', summary='Найти отели')
async def get_hotels(
    hotel_service: Hotels,
    filters: Annotated[HotelFilters, Query()],
) -> list[HotelResponse]:
    """Возвращает список отелей с фильтром по городу и пагинацией."""
    hotels = await hotel_service.get_hotels(filters)
    return [HotelResponse.model_validate(hotel) for hotel in hotels]


@router.get('/{hotel_id}', summary='Получить отель по ID')
async def get_hotel(
    hotel_id: PositiveInt, hotel_service: Hotels
) -> HotelResponse:
    """Возвращает название, адрес, описание отеля и ID города."""
    hotel = await hotel_service.get_hotel(hotel_id)
    return HotelResponse.model_validate(hotel)


@router.post(
    '',
    summary='Добавить отель',
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
async def create_hotel(
    data: HotelCreateRequest, hotel_service: Hotels
) -> HotelResponse:
    """Администратор добавляет отель в выбранном городе."""
    hotel = await hotel_service.create_hotel(data)
    return HotelResponse.model_validate(hotel)


@router.patch(
    '/{hotel_id}',
    dependencies=[Depends(require_admin)],
    summary='Изменить данные отеля',
)
async def update_hotel(
    hotel_id: PositiveInt,
    data: HotelUpdateRequest,
    hotel_service: Hotels,
) -> HotelResponse:
    """Администратор обновляет указанные поля отеля."""
    hotel = await hotel_service.update_hotel(hotel_id, data)
    return HotelResponse.model_validate(hotel)


@router.delete(
    '/{hotel_id}',
    summary='Удалить отель',
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
async def delete_hotel(hotel_id: PositiveInt, hotel_service: Hotels) -> None:
    """Администратор удаляет отель без номеров."""
    await hotel_service.delete_hotel(hotel_id)
