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

router = APIRouter(prefix='/rooms', tags=['rooms'])


@router.get('')
async def get_rooms(
    room_service: Rooms,
    filters: Annotated[RoomFilters, Query()],
) -> list[RoomResponse]:
    """Поиск по цене за ночь. Даты заезда и выезда указываются вместе."""
    rooms = await room_service.get_rooms(filters)
    return [RoomResponse.model_validate(room) for room in rooms]


@router.get('/{room_id}')
async def get_room(room_id: PositiveInt, room_service: Rooms) -> RoomResponse:
    room = await room_service.get_room(room_id)
    return RoomResponse.model_validate(room)


@router.post(
    '',
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
async def create_room(
    data: RoomCreateRequest, room_service: Rooms
) -> RoomResponse:
    room = await room_service.create_room(data)
    return RoomResponse.model_validate(room)


@router.patch('/{room_id}', dependencies=[Depends(require_admin)])
async def update_room(
    room_id: PositiveInt,
    data: RoomUpdateRequest,
    room_service: Rooms,
) -> RoomResponse:
    room = await room_service.update_room(room_id, data)
    return RoomResponse.model_validate(room)


@router.delete(
    '/{room_id}',
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
async def delete_room(room_id: PositiveInt, room_service: Rooms) -> None:
    await room_service.delete_room(room_id)
