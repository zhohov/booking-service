from datetime import date
from decimal import Decimal
from typing import Annotated, Optional, Self

from pydantic import BaseModel, ConfigDict, Field, PositiveInt, model_validator

RoomNumber = Annotated[str, Field(min_length=1, max_length=20)]
PricePerNight = Annotated[
    Decimal, Field(gt=0, max_digits=12, decimal_places=2)
]


class RoomFilters(BaseModel):
    """
    При указании дат - возвращаются доступные номера
    """

    model_config = ConfigDict(extra='forbid')

    hotel_id: Optional[PositiveInt] = None
    city_id: Optional[PositiveInt] = None
    check_in: Optional[date] = None
    check_out: Optional[date] = None
    min_price: Optional[Decimal] = Field(
        default=None, ge=0, max_digits=12, decimal_places=2
    )
    max_price: Optional[Decimal] = Field(
        default=None, ge=0, max_digits=12, decimal_places=2
    )
    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)

    @model_validator(mode='after')
    def validate_ranges(self) -> Self:
        if (self.check_in is None) != (self.check_out is None):
            raise ValueError('Укажите обе даты заезда и выезда')

        if self.check_in is not None and self.check_out is not None:
            if self.check_out <= self.check_in:
                raise ValueError('Дата выезда должна быть позже даты заезда')

        if self.min_price is not None and self.max_price is not None:
            if self.min_price > self.max_price:
                raise ValueError('Минимальная цена выше максимальной')

        return self


class RoomCreateRequest(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)

    hotel_id: PositiveInt
    number: RoomNumber
    price_per_night: PricePerNight


class RoomUpdateRequest(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)

    number: Optional[RoomNumber] = None
    price_per_night: Optional[PricePerNight] = None

    @model_validator(mode='after')
    def validate_changes(self) -> Self:
        if not self.model_fields_set:
            raise ValueError('Укажите хотя бы одно поле')
        for field in self.model_fields_set:
            if getattr(self, field) is None:
                raise ValueError(f'Поле {field} не может быть null')
        return self


class RoomResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    hotel_id: int
    number: str
    price_per_night: Decimal
