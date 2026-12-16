from datetime import date
from typing import Optional

from pydantic import BaseModel


def validate_update(
    data: BaseModel,
    nullable_fields: tuple[str, ...] = (),
) -> None:
    if not data.model_fields_set:
        raise ValueError('Укажите хотя бы одно поле')

    for field in data.model_fields_set:
        if field not in nullable_fields and getattr(data, field) is None:
            raise ValueError(f'Поле {field} не может быть null')


def validate_date_range(
    check_in: Optional[date], check_out: Optional[date]
) -> None:
    if check_in is None or check_out is None:
        return
    if check_out <= check_in:
        raise ValueError('Дата выезда должна быть позже даты заезда')


def validate_booking_dates(check_in: date, check_out: date) -> None:
    if check_in < date.today():
        raise ValueError('Дата заезда не может быть в прошлом')

    validate_date_range(check_in, check_out)
