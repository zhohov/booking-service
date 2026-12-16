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

router = APIRouter(prefix='/bookings', tags=['Бронирования'])
admin_router = APIRouter(
    prefix='/admin/bookings',
    tags=['Бронирования (администратор)'],
    dependencies=[Depends(require_admin)],
)


@router.post(
    '', status_code=status.HTTP_201_CREATED, summary='Забронировать номер'
)
async def create_booking(
    data: BookingCreateRequest, user: CurrentUser, bookings: Bookings
) -> BookingResponse:
    """Создаёт бронь в статусе `pending` и фиксирует цену за ночь."""
    booking = await bookings.create_booking(data, user_id=user.id)
    return BookingResponse.model_validate(booking)


@router.get('', summary='Получить свои бронирования')
async def get_bookings(
    filters: Annotated[BookingFilters, Query()],
    user: CurrentUser,
    bookings: Bookings,
) -> list[BookingResponse]:
    """Возвращает свои бронирования с фильтрами по статусу и датам."""
    items = await bookings.get_bookings(filters, user_id=user.id)
    return [BookingResponse.model_validate(item) for item in items]


@router.get('/{booking_id}', summary='Получить детали своей брони')
async def get_booking(
    booking_id: PositiveInt,
    user: CurrentUser,
    bookings: Bookings,
    rooms: Rooms,
    hotels: Hotels,
) -> BookingDetails:
    """Возвращает данные брони, отеля, номер комнаты и стоимость проживания."""
    booking = await bookings.get_booking(booking_id, user_id=user.id)
    return await _get_details(booking, rooms, hotels)


@router.patch('/{booking_id}', summary='Изменить даты бронирования')
async def update_booking(
    booking_id: PositiveInt,
    data: BookingUpdateRequest,
    user: CurrentUser,
    bookings: Bookings,
) -> BookingResponse:
    """Меняет даты брони в статусе `pending` и пересчитывает стоимость."""
    booking = await bookings.update_booking(booking_id, data, user_id=user.id)
    return BookingResponse.model_validate(booking)


@router.post('/{booking_id}/confirm', summary='Подтвердить бронирование')
async def confirm_booking(
    booking_id: PositiveInt, user: CurrentUser, bookings: Bookings
) -> BookingResponse:
    """Переводит бронь из `pending` в `confirmed`."""
    booking = await bookings.confirm_booking(booking_id, user_id=user.id)
    return BookingResponse.model_validate(booking)


@router.post('/{booking_id}/cancel', summary='Отменить бронирование')
async def cancel_booking(
    booking_id: PositiveInt, user: CurrentUser, bookings: Bookings
) -> BookingResponse:
    """Переводит бронь в `cancelled` и освобождает номер на выбранные даты."""
    booking = await bookings.cancel_booking(booking_id, user_id=user.id)
    return BookingResponse.model_validate(booking)


@router.delete(
    '/{booking_id}',
    status_code=status.HTTP_204_NO_CONTENT,
    summary='Удалить бронь из истории',
)
async def delete_booking(
    booking_id: PositiveInt, user: CurrentUser, bookings: Bookings
) -> None:
    """Удаляет отменённую бронь из истории пользователя."""
    await bookings.delete_booking(booking_id, user_id=user.id)


@admin_router.get('', summary='Получить бронирования всех пользователей')
async def get_all_bookings(
    filters: Annotated[AdminBookingFilters, Query()], bookings: Bookings
) -> list[BookingResponse]:
    """
    Возвращает администратору все брони с фильтрами по отелю, номеру,
    пользователю, статусу и датам.
    """
    items = await bookings.get_all_bookings(filters)
    return [BookingResponse.model_validate(item) for item in items]


@admin_router.get(
    '/{booking_id}', summary='Получить детали брони и данные гостя'
)
async def get_admin_booking(
    booking_id: PositiveInt,
    bookings: Bookings,
    rooms: Rooms,
    hotels: Hotels,
    users: Users,
) -> AdminBookingDetails:
    """Возвращает администратору детали брони и контактные данные гостя."""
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
