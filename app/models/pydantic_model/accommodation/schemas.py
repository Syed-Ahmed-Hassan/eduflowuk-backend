from datetime import date, datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, EmailStr

class AccommodationCreate(BaseModel):
    university_id: int
    name: str | None = None
    type: Literal['on-campus', 'off-campus'] | None = None
    room_type: Literal['shared', 'en-suite', 'studio'] | None = None
    price_min: Decimal | None = None
    price_max: Decimal | None = None
    facilities: dict[str, Any] | list[Any] | None = None
    is_available: bool | None = None
    campus: str | None = None
    price_period: Literal['week'] | None = None
    contract_weeks: int | None = None

class AccommodationUpdate(BaseModel):
    university_id: int | None = None
    name: str | None = None
    type: Literal['on-campus', 'off-campus'] | None = None
    room_type: Literal['shared', 'en-suite', 'studio'] | None = None
    price_min: Decimal | None = None
    price_max: Decimal | None = None
    facilities: dict[str, Any] | list[Any] | None = None
    is_available: bool | None = None
    campus: str | None = None
    price_period: Literal['week'] | None = None
    contract_weeks: int | None = None

class AccommodationOut(BaseModel):
    id: int
    university_id: int
    name: str | None
    type: Literal['on-campus', 'off-campus'] | None
    room_type: Literal['shared', 'en-suite', 'studio'] | None
    price_min: Decimal | None
    price_max: Decimal | None
    facilities: dict[str, Any] | list[Any] | None
    is_available: bool | None

class AccommodationListResponse(BaseModel):
    page: int
    limit: int
    total: int
    accommodations: list[AccommodationOut]
