from datetime import date, datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, EmailStr

DegreeLevel = Literal['foundation', 'bachelor', 'integrated-master', 'pgcert', 'pgdip', 'master', 'phd']
Campus = Literal['singleton-park', 'bay']
ApplicationRoute = Literal['ucas', 'direct', 'partner']

class ProgramCreate(BaseModel):
    university_id: int
    faculty_id: int | None = None
    title: str
    degree_level: DegreeLevel | None = None
    mode: Literal['full-time', 'part-time'] | None = None
    duration_months: int | None = None
    intake: str | None = None
    description: str | None = None
    career_outcomes: str | None = None
    tuition_fee_home: Decimal | None = None
    tuition_fee_international: Decimal | None = None
    application_deadline: date | None = None
    start_date: date | None = None
    subject_area: str | None = None
    campus: Campus | None = None
    application_route: ApplicationRoute | None = None
    ucas_code: str | None = None
    course_url: str | None = None
    fee_year: str | None = None
    last_verified_at: datetime | None = None

class ProgramUpdate(BaseModel):
    university_id: int | None = None
    faculty_id: int | None = None
    title: str | None = None
    degree_level: DegreeLevel | None = None
    mode: Literal['full-time', 'part-time'] | None = None
    duration_months: int | None = None
    intake: str | None = None
    description: str | None = None
    career_outcomes: str | None = None
    tuition_fee_home: Decimal | None = None
    tuition_fee_international: Decimal | None = None
    application_deadline: date | None = None
    start_date: date | None = None
    subject_area: str | None = None
    campus: Campus | None = None
    application_route: ApplicationRoute | None = None
    ucas_code: str | None = None
    course_url: str | None = None
    fee_year: str | None = None
    last_verified_at: datetime | None = None

class ProgramOut(BaseModel):
    id: int
    created_at: datetime
    university_id: int
    faculty_id: int | None
    title: str
    degree_level: DegreeLevel | None
    mode: Literal['full-time', 'part-time'] | None
    duration_months: int | None
    intake: str | None
    description: str | None
    career_outcomes: str | None
    tuition_fee_home: Decimal | None
    tuition_fee_international: Decimal | None
    application_deadline: date | None
    start_date: date | None
    subject_area: str | None = None
    campus: Campus | None = None
    application_route: ApplicationRoute | None = None
    ucas_code: str | None = None
    course_url: str | None = None
    fee_year: str | None = None
    last_verified_at: datetime | None = None

class ProgramListResponse(BaseModel):
    page: int
    limit: int
    total: int
    programs: list[ProgramOut]
