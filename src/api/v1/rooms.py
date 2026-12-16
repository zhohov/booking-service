from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from pydantic import PositiveInt

from src.api.dependencies import Rooms, require_admin
from src.schemas import (
    RoomCreateRequest,
    RoomFilters,
    RoomResponse,
    RoomUpdateRequest,
)

router = APIRouter(prefix='/rooms', tags=['Номера'])


@router.get('', summary='Найти свободные номера')
async def get_rooms(
    room_service: Rooms,
    filters: Annotated[RoomFilters, Query()],
) -> list[RoomResponse]:
    """
    Ищет номера по городу, отелю и цене за ночь. Если указаны даты,
    возвращает только свободные номера.
    """
    rooms = await room_service.get_rooms(filters)
    return [RoomResponse.model_validate(room) for room in rooms]


@router.get('/{room_id}', summary='Получить номер по ID')
async def get_room(room_id: PositiveInt, room_service: Rooms) -> RoomResponse:
    """Возвращает номер комнаты, ID отеля и цену за ночь."""
    room = await room_service.get_room(room_id)
    return RoomResponse.model_validate(room)


@router.post(
    '',
    summary='Добавить номер в отель',
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
async def create_room(
    data: RoomCreateRequest, room_service: Rooms
) -> RoomResponse:
    """Администратор добавляет номер в выбранный отель."""
    room = await room_service.create_room(data)
    return RoomResponse.model_validate(room)


@router.patch(
    '/{room_id}',
    dependencies=[Depends(require_admin)],
    summary='Изменить номер или цену за ночь',
)
async def update_room(
    room_id: PositiveInt,
    data: RoomUpdateRequest,
    room_service: Rooms,
) -> RoomResponse:
    """Администратор меняет номер комнаты или цену за ночь."""
    room = await room_service.update_room(room_id, data)
    return RoomResponse.model_validate(room)


@router.delete(
    '/{room_id}',
    summary='Удалить номер',
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
async def delete_room(room_id: PositiveInt, room_service: Rooms) -> None:
    """Администратор удаляет номер без связанных бронирований."""
    await room_service.delete_room(room_id)
