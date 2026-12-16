from datetime import date
from typing import Optional

from src.errors import (
    BookingNotFoundError,
    InvalidBookingStatusError,
    RoomNotFoundError,
    RoomUnavailableError,
)
from src.interfaces.repositories import (
    AbstractBookingRepository,
    AbstractRoomRepository,
)
from src.models import Booking, Room
from src.models.booking import BookingStatus
from src.schemas import (
    AdminBookingFilters,
    BookingCreateRequest,
    BookingFilters,
    BookingUpdateRequest,
)


class BookingService:
    """
    Репозитории бронирований и номеров работают в одной транзакции
    """

    def __init__(
        self,
        bookings: AbstractBookingRepository,
        rooms: AbstractRoomRepository,
    ) -> None:
        self.bookings = bookings
        self.rooms = rooms

    async def get_booking(self, booking_id: int, *, user_id: int) -> Booking:
        return await self._get_booking(booking_id, user_id=user_id)

    async def get_bookings(
        self, filters: BookingFilters, *, user_id: int
    ) -> list[Booking]:
        return await self.bookings.get_list(filters, user_id=user_id)

    async def get_admin_booking(self, booking_id: int) -> Booking:
        return await self._get_booking(booking_id, user_id=None)

    async def get_all_bookings(
        self, filters: AdminBookingFilters
    ) -> list[Booking]:
        return await self.bookings.get_list(filters, user_id=None)

    async def create_booking(
        self, data: BookingCreateRequest, *, user_id: int
    ) -> Booking:
        room = await self._get_available_room(
            data.room_id, data.check_in, data.check_out
        )
        booking = Booking(
            user_id=user_id,
            room_id=room.id,
            check_in=data.check_in,
            check_out=data.check_out,
            price_per_night=room.price_per_night,
            status=BookingStatus.PENDING,
        )
        await self.bookings.save(booking)
        return booking

    async def update_booking(
        self, booking_id: int, data: BookingUpdateRequest, *, user_id: int
    ) -> Booking:
        booking = await self._get_booking(
            booking_id, user_id=user_id, for_update=True
        )
        if booking.status != BookingStatus.PENDING:
            raise InvalidBookingStatusError

        await self._get_available_room(
            booking.room_id,
            data.check_in,
            data.check_out,
            exclude_booking_id=booking.id,
        )
        booking.check_in = data.check_in
        booking.check_out = data.check_out
        await self.bookings.save(booking)
        return booking

    async def confirm_booking(
        self, booking_id: int, *, user_id: int
    ) -> Booking:
        booking = await self._get_booking(
            booking_id, user_id=user_id, for_update=True
        )
        if booking.status != BookingStatus.PENDING:
            raise InvalidBookingStatusError

        booking.status = BookingStatus.CONFIRMED
        await self.bookings.save(booking)
        return booking

    async def cancel_booking(
        self, booking_id: int, *, user_id: int
    ) -> Booking:
        booking = await self._get_booking(
            booking_id, user_id=user_id, for_update=True
        )
        if booking.status not in (
            BookingStatus.PENDING,
            BookingStatus.CONFIRMED,
        ):
            raise InvalidBookingStatusError

        booking.status = BookingStatus.CANCELLED
        await self.bookings.save(booking)
        return booking

    async def delete_booking(self, booking_id: int, *, user_id: int) -> None:
        booking = await self._get_booking(
            booking_id, user_id=user_id, for_update=True
        )
        if booking.status != BookingStatus.CANCELLED:
            raise InvalidBookingStatusError

        if not await self.bookings.delete(booking_id, user_id=user_id):
            raise BookingNotFoundError

    async def _get_booking(
        self,
        booking_id: int,
        *,
        user_id: Optional[int],
        for_update: bool = False,
    ) -> Booking:
        booking = await self.bookings.get_by_id(
            booking_id, user_id=user_id, for_update=for_update
        )
        if booking is None:
            raise BookingNotFoundError
        return booking

    async def _get_available_room(
        self,
        room_id: int,
        check_in: date,
        check_out: date,
        *,
        exclude_booking_id: Optional[int] = None,
    ) -> Room:
        # Блокируем номер до проверки дат, даже если у него ещё нет броней.
        room = await self.rooms.get_for_update(room_id)
        if room is None:
            raise RoomNotFoundError

        if await self.bookings.has_overlap(
            room_id,
            check_in,
            check_out,
            exclude_booking_id=exclude_booking_id,
        ):
            raise RoomUnavailableError
        return room
