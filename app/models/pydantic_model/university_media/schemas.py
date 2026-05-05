from datetime import date, datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, EmailStr

class UniversityMediaCreate(BaseModel):
    university_id: int
    media_type: Literal['image', 'video'] | None = None
    url: str
    title: str | None = None
    is_featured: bool | None = None

class UniversityMediaUpdate(BaseModel):
    university_id: int | None = None
    media_type: Literal['image', 'video'] | None = None
    url: str | None = None
    title: str | None = None
    is_featured: bool | None = None

class UniversityMediaOut(BaseModel):
    id: int
    university_id: int
    media_type: Literal['image', 'video'] | None
    url: str
    title: str | None
    is_featured: bool | None

class UniversityMediaListResponse(BaseModel):
    page: int
    limit: int
    total: int
    university_media: list[UniversityMediaOut]
