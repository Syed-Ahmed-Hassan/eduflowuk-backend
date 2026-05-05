from datetime import date, datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, EmailStr

class ProgramCreate(BaseModel):
    university_id: int
    faculty_id: int | None = None
    title: str
    degree_level: Literal['bachelor', 'master', 'phd'] | None = None
    mode: Literal['full-time', 'part-time'] | None = None
    duration_months: int | None = None
    intake: str | None = None
    description: str | None = None
    career_outcomes: str | None = None
    tuition_fee_home: Decimal | None = None
    tuition_fee_international: Decimal | None = None
    application_deadline: date | None = None
    start_date: date | None = None

class ProgramUpdate(BaseModel):
    university_id: int | None = None
    faculty_id: int | None = None
    title: str | None = None
    degree_level: Literal['bachelor', 'master', 'phd'] | None = None
    mode: Literal['full-time', 'part-time'] | None = None
    duration_months: int | None = None
    intake: str | None = None
    description: str | None = None
    career_outcomes: str | None = None
    tuition_fee_home: Decimal | None = None
    tuition_fee_international: Decimal | None = None
    application_deadline: date | None = None
    start_date: date | None = None

class ProgramOut(BaseModel):
    id: int
    created_at: datetime
    university_id: int
    faculty_id: int | None
    title: str
    degree_level: Literal['bachelor', 'master', 'phd'] | None
    mode: Literal['full-time', 'part-time'] | None
    duration_months: int | None
    intake: str | None
    description: str | None
    career_outcomes: str | None
    tuition_fee_home: Decimal | None
    tuition_fee_international: Decimal | None
    application_deadline: date | None
    start_date: date | None

class ProgramListResponse(BaseModel):
    page: int
    limit: int
    total: int
    programs: list[ProgramOut]
