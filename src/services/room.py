from src.errors import RoomNotFoundError
from src.interfaces.repositories import AbstractRoomRepository
from src.models import Room
from src.schemas import RoomCreateRequest, RoomFilters, RoomUpdateRequest


class RoomService:
    def __init__(self, rooms: AbstractRoomRepository) -> None:
        self.rooms = rooms

    async def get_room(self, room_id: int) -> Room:
        room = await self.rooms.get_by_id(room_id)
        if room is None:
            raise RoomNotFoundError
        return room

    async def get_rooms(self, filters: RoomFilters) -> list[Room]:
        return await self.rooms.get_list(filters)

    async def create_room(self, data: RoomCreateRequest) -> Room:
        room = Room(**data.model_dump())
        await self.rooms.save(room)
        return room

    async def update_room(self, room_id: int, data: RoomUpdateRequest) -> Room:
        room = await self.get_room(room_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(room, field, value)
        await self.rooms.save(room)
        return room

    async def delete_room(self, room_id: int) -> None:
        if not await self.rooms.delete(room_id):
            raise RoomNotFoundError
