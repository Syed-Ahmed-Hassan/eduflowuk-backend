from datetime import date, datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, EmailStr

class ScholarshipCreate(BaseModel):
    university_id: int
    name: str
    description: str | None = None
    amount: Decimal | None = None
    eligibility_criteria: str | None = None
    deadline: date | None = None

class ScholarshipUpdate(BaseModel):
    university_id: int | None = None
    name: str | None = None
    description: str | None = None
    amount: Decimal | None = None
    eligibility_criteria: str | None = None
    deadline: date | None = None

class ScholarshipOut(BaseModel):
    id: int
    university_id: int
    name: str
    description: str | None
    amount: Decimal | None
    eligibility_criteria: str | None
    deadline: date | None

class ScholarshipListResponse(BaseModel):
    page: int
    limit: int
    total: int
    scholarships: list[ScholarshipOut]
