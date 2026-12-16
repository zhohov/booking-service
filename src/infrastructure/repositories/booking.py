from datetime import date
from typing import Optional

from sqlalchemy import Select, delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.interfaces.repositories import AbstractBookingRepository
from src.models import Booking, Room
from src.models.booking import BookingStatus
from src.schemas import AdminBookingFilters, BookingFilters


def overlapping_bookings(
    check_in: date, check_out: date
) -> Select[tuple[int]]:
    """
    Брони, которые занимают хотя бы одну ночь указанного периода
    """
    return select(Booking.id).where(
        Booking.status.in_([BookingStatus.PENDING, BookingStatus.CONFIRMED]),
        Booking.check_in < check_out,
        Booking.check_out > check_in,
    )


class BookingRepository(AbstractBookingRepository):
    """
    Реализация репозитория бронирований для SQLAlchemy
    """

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(
        self,
        booking_id: int,
        *,
        user_id: Optional[int],
        for_update: bool = False,
    ) -> Optional[Booking]:
        query = select(Booking).where(Booking.id == booking_id)
        if user_id is not None:
            query = query.where(Booking.user_id == user_id)
        if for_update:
            query = query.with_for_update().execution_options(
                populate_existing=True
            )
        return await self.session.scalar(query)

    async def get_list(
        self, filters: BookingFilters, *, user_id: Optional[int]
    ) -> list[Booking]:
        """Дата фильтрует по пересечению с периодом, включая историю."""
        query = select(Booking)
        if user_id is not None:
            query = query.where(Booking.user_id == user_id)
        if filters.status is not None:
            query = query.where(Booking.status == filters.status)
        if filters.check_in is not None:
            query = query.where(Booking.check_out > filters.check_in)
        if filters.check_out is not None:
            query = query.where(Booking.check_in < filters.check_out)

        if isinstance(filters, AdminBookingFilters):
            if filters.user_id is not None:
                query = query.where(Booking.user_id == filters.user_id)
            if filters.room_id is not None:
                query = query.where(Booking.room_id == filters.room_id)
            if filters.hotel_id is not None:
                query = query.join(Room).where(
                    Room.hotel_id == filters.hotel_id
                )

        query = (
            query.order_by(Booking.id.desc())
            .limit(filters.limit)
            .offset(filters.offset)
        )
        result = await self.session.scalars(query)
        return list(result)

    async def has_overlap(
        self,
        room_id: int,
        check_in: date,
        check_out: date,
        *,
        exclude_booking_id: Optional[int] = None,
    ) -> bool:
        query = overlapping_bookings(check_in, check_out).where(
            Booking.room_id == room_id
        )
        if exclude_booking_id is not None:
            query = query.where(Booking.id != exclude_booking_id)
        return bool(await self.session.scalar(select(query.exists())))

    async def save(self, booking: Booking) -> None:
        self.session.add(booking)
        await self.session.flush()

    async def delete(self, booking_id: int, *, user_id: int) -> bool:
        query = (
            delete(Booking)
            .where(
                Booking.id == booking_id,
                Booking.user_id == user_id,
                Booking.status == BookingStatus.CANCELLED,
            )
            .returning(Booking.id)
        )
        return await self.session.scalar(query) is not None
