from datetime import date, datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, EmailStr

class FacultyCreate(BaseModel):
    university_id: int
    name: str
    description: str | None = None

class FacultyUpdate(BaseModel):
    university_id: int | None = None
    name: str | None = None
    description: str | None = None

class FacultyOut(BaseModel):
    id: int
    university_id: int
    name: str
    description: str | None

class FacultyListResponse(BaseModel):
    page: int
    limit: int
    total: int
    faculties: list[FacultyOut]
