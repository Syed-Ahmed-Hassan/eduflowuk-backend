from datetime import date, datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, EmailStr

class ResearchAreaCreate(BaseModel):
    university_id: int
    title: str | None = None
    description: str | None = None

class ResearchAreaUpdate(BaseModel):
    university_id: int | None = None
    title: str | None = None
    description: str | None = None

class ResearchAreaOut(BaseModel):
    id: int
    university_id: int
    title: str | None
    description: str | None

class ResearchAreaListResponse(BaseModel):
    page: int
    limit: int
    total: int
    research_areas: list[ResearchAreaOut]
