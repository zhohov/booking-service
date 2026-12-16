from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from pydantic import PositiveInt

from src.api.dependencies import (
    Bookings,
    CurrentUser,
    Hotels,
    Rooms,
    Users,
    require_admin,
)
from src.models import Booking
from src.schemas import (
    AdminBookingDetails,
    AdminBookingFilters,
    BookingCreateRequest,
    BookingDetails,
    BookingFilters,
    BookingResponse,
    BookingUpdateRequest,
    HotelResponse,
    UserResponse,
)
from src.services.hotel import HotelService
from src.services.room import RoomService

router = APIRouter(prefix='/bookings', tags=['bookings'])
admin_router = APIRouter(
    prefix='/admin/bookings',
    tags=['admin'],
    dependencies=[Depends(require_admin)],
)


@router.post('', status_code=status.HTTP_201_CREATED)
async def create_booking(
    data: BookingCreateRequest, user: CurrentUser, bookings: Bookings
) -> BookingResponse:
    booking = await bookings.create_booking(data, user_id=user.id)
    return BookingResponse.model_validate(booking)


@router.get('')
async def get_bookings(
    filters: Annotated[BookingFilters, Query()],
    user: CurrentUser,
    bookings: Bookings,
) -> list[BookingResponse]:
    items = await bookings.get_bookings(filters, user_id=user.id)
    return [BookingResponse.model_validate(item) for item in items]


@router.get('/{booking_id}')
async def get_booking(
    booking_id: PositiveInt,
    user: CurrentUser,
    bookings: Bookings,
    rooms: Rooms,
    hotels: Hotels,
) -> BookingDetails:
    booking = await bookings.get_booking(booking_id, user_id=user.id)
    return await _get_details(booking, rooms, hotels)


@router.patch('/{booking_id}')
async def update_booking(
    booking_id: PositiveInt,
    data: BookingUpdateRequest,
    user: CurrentUser,
    bookings: Bookings,
) -> BookingResponse:
    booking = await bookings.update_booking(booking_id, data, user_id=user.id)
    return BookingResponse.model_validate(booking)


@router.post('/{booking_id}/confirm')
async def confirm_booking(
    booking_id: PositiveInt, user: CurrentUser, bookings: Bookings
) -> BookingResponse:
    booking = await bookings.confirm_booking(booking_id, user_id=user.id)
    return BookingResponse.model_validate(booking)


@router.post('/{booking_id}/cancel')
async def cancel_booking(
    booking_id: PositiveInt, user: CurrentUser, bookings: Bookings
) -> BookingResponse:
    booking = await bookings.cancel_booking(booking_id, user_id=user.id)
    return BookingResponse.model_validate(booking)


@router.delete('/{booking_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_booking(
    booking_id: PositiveInt, user: CurrentUser, bookings: Bookings
) -> None:
    await bookings.delete_booking(booking_id, user_id=user.id)


@admin_router.get('')
async def get_all_bookings(
    filters: Annotated[AdminBookingFilters, Query()], bookings: Bookings
) -> list[BookingResponse]:
    items = await bookings.get_all_bookings(filters)
    return [BookingResponse.model_validate(item) for item in items]


@admin_router.get('/{booking_id}')
async def get_admin_booking(
    booking_id: PositiveInt,
    bookings: Bookings,
    rooms: Rooms,
    hotels: Hotels,
    users: Users,
) -> AdminBookingDetails:
    booking = await bookings.get_admin_booking(booking_id)
    details = await _get_details(booking, rooms, hotels)
    guest = await users.get_user(booking.user_id)
    return AdminBookingDetails(
        booking=details.booking,
        room_number=details.room_number,
        hotel=details.hotel,
        guest=UserResponse.model_validate(guest, from_attributes=True),
    )


async def _get_details(
    booking: Booking, rooms: RoomService, hotels: HotelService
) -> BookingDetails:
    room = await rooms.get_room(booking.room_id)
    hotel = await hotels.get_hotel(room.hotel_id)
    return BookingDetails(
        booking=BookingResponse.model_validate(booking),
        room_number=room.number,
        hotel=HotelResponse.model_validate(hotel),
    )
