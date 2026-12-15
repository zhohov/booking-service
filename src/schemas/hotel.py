from typing import Annotated, Optional, Self

from pydantic import BaseModel, ConfigDict, Field, PositiveInt, model_validator

HotelName = Annotated[str, Field(min_length=1, max_length=200)]
HotelAddress = Annotated[str, Field(min_length=1, max_length=300)]


class HotelFilters(BaseModel):
    model_config = ConfigDict(extra='forbid')

    city_id: Optional[PositiveInt] = None
    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)


class HotelCreateRequest(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)

    city_id: PositiveInt
    name: HotelName
    address: HotelAddress
    description: Optional[str] = None


class HotelUpdateRequest(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)

    city_id: Optional[PositiveInt] = None
    name: Optional[HotelName] = None
    address: Optional[HotelAddress] = None
    description: Optional[str] = None

    @model_validator(mode='after')
    def validate_changes(self) -> Self:
        """Только description можно явно сбросить в null"""
        if not self.model_fields_set:
            raise ValueError('Укажите хотя бы одно поле')
        for field in self.model_fields_set - {'description'}:
            if getattr(self, field) is None:
                raise ValueError(f'Поле {field} не может быть null')
        return self


class HotelResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    city_id: int
    name: str
    address: str
    description: Optional[str]
