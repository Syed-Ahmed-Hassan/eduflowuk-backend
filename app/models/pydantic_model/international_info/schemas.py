from datetime import date, datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, EmailStr

class InternationalInfoCreate(BaseModel):
    university_id: int
    support_services: str | None = None
    visa_guidance: str | None = None
    english_requirements: str | None = None
    country_specific_info: dict[str, Any] | list[Any] | None = None

class InternationalInfoUpdate(BaseModel):
    university_id: int | None = None
    support_services: str | None = None
    visa_guidance: str | None = None
    english_requirements: str | None = None
    country_specific_info: dict[str, Any] | list[Any] | None = None

class InternationalInfoOut(BaseModel):
    id: int
    university_id: int
    support_services: str | None
    visa_guidance: str | None
    english_requirements: str | None
    country_specific_info: dict[str, Any] | list[Any] | None

class InternationalInfoListResponse(BaseModel):
    page: int
    limit: int
    total: int
    international_info: list[InternationalInfoOut]
