from datetime import date, datetime
from decimal import Decimal
from typing import Optional, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    PositiveInt,
    computed_field,
    model_validator,
)

from src.models.booking import BookingStatus

from .hotel import HotelResponse
from .user import UserResponse
from .validators import (
    validate_booking_dates,
    validate_date_range,
)


class BookingDates(BaseModel):
    """
    Схема с датами заезда и выезда, используется для
    переопределения
    """

    model_config = ConfigDict(extra='forbid')

    check_in: date
    check_out: date

    @model_validator(mode='after')
    def validate_dates(self) -> Self:
        validate_booking_dates(self.check_in, self.check_out)
        return self


class BookingCreateRequest(BookingDates):
    room_id: PositiveInt


class BookingUpdateRequest(BookingDates):
    pass


class BookingFilters(BaseModel):
    """
    Фильтры списка бронирований пользователя
    """

    model_config = ConfigDict(extra='forbid')

    status: Optional[BookingStatus] = None
    check_in: Optional[date] = None
    check_out: Optional[date] = None
    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)

    @model_validator(mode='after')
    def validate_dates(self) -> Self:
        validate_date_range(self.check_in, self.check_out)
        return self


class AdminBookingFilters(BookingFilters):
    """
    Админ может смотреть информацию по всем бронированиям
    """

    hotel_id: Optional[PositiveInt] = None
    room_id: Optional[PositiveInt] = None
    user_id: Optional[PositiveInt] = None


class BookingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    room_id: int
    check_in: date
    check_out: date
    price_per_night: Decimal
    status: BookingStatus
    created_at: datetime

    @computed_field
    @property
    def total_price(self) -> Decimal:
        return self.price_per_night * (self.check_out - self.check_in).days


class BookingDetails(BaseModel):
    booking: BookingResponse
    hotel: HotelResponse
    room_number: str


class AdminBookingDetails(BookingDetails):
    guest: UserResponse
