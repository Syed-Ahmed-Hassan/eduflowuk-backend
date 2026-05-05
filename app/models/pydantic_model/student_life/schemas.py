from datetime import date, datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, EmailStr

class StudentLifeCreate(BaseModel):
    university_id: int
    category: Literal['societies', 'sports', 'events'] | None = None
    title: str | None = None
    description: str | None = None

class StudentLifeUpdate(BaseModel):
    university_id: int | None = None
    category: Literal['societies', 'sports', 'events'] | None = None
    title: str | None = None
    description: str | None = None

class StudentLifeOut(BaseModel):
    id: int
    university_id: int
    category: Literal['societies', 'sports', 'events'] | None
    title: str | None
    description: str | None

class StudentLifeListResponse(BaseModel):
    page: int
    limit: int
    total: int
    student_life: list[StudentLifeOut]
