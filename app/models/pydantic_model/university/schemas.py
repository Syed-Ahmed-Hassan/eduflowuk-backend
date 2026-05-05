from datetime import date, datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, EmailStr

class UniversityCreate(BaseModel):
    name: str
    slug: str | None = None
    logo_url: str | None = None
    banner_url: str | None = None
    description: str | None = None
    short_description: str | None = None
    tagline: str | None = None
    website_url: str | None = None
    country: str | None = None
    city: str | None = None
    address: str | None = None
    latitude: Decimal | None = None
    longitude: Decimal | None = None
    established_year: int | None = None
    university_type: Literal['public', 'private'] | None = None
    ranking_global: int | None = None
    ranking_uk: int | None = None
    total_students: int | None = None
    international_students: int | None = None
    email: EmailStr | None = None
    phone: str | None = None
    created_by: int | None = None
    is_verified: bool | None = None

class UniversityUpdate(BaseModel):
    name: str | None = None
    slug: str | None = None
    logo_url: str | None = None
    banner_url: str | None = None
    description: str | None = None
    short_description: str | None = None
    tagline: str | None = None
    website_url: str | None = None
    country: str | None = None
    city: str | None = None
    address: str | None = None
    latitude: Decimal | None = None
    longitude: Decimal | None = None
    established_year: int | None = None
    university_type: Literal['public', 'private'] | None = None
    ranking_global: int | None = None
    ranking_uk: int | None = None
    total_students: int | None = None
    international_students: int | None = None
    email: EmailStr | None = None
    phone: str | None = None
    created_by: int | None = None
    is_verified: bool | None = None

class UniversityOut(BaseModel):
    id: int
    created_at: datetime
    updated_at: datetime
    name: str
    slug: str | None
    logo_url: str | None
    banner_url: str | None
    description: str | None
    short_description: str | None
    tagline: str | None
    website_url: str | None
    country: str | None
    city: str | None
    address: str | None
    latitude: Decimal | None
    longitude: Decimal | None
    established_year: int | None
    university_type: Literal['public', 'private'] | None
    ranking_global: int | None
    ranking_uk: int | None
    total_students: int | None
    international_students: int | None
    email: EmailStr | None
    phone: str | None
    created_by: int | None
    is_verified: bool | None

class UniversityListResponse(BaseModel):
    page: int
    limit: int
    total: int
    universities: list[UniversityOut]
