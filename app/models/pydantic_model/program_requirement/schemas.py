from datetime import date, datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, EmailStr

class ProgramRequirementCreate(BaseModel):
    program_id: int
    min_ielts: Decimal | None = None
    min_toefl: int | None = None
    min_gpa: Decimal | None = None
    required_documents: dict[str, Any] | list[Any] | None = None
    english_language_required: bool | None = None
    min_ielts_component: Decimal | None = None
    min_degree_class: str | None = None
    min_ucas_points: int | None = None
    accepted_qualifications: dict[str, Any] | list[Any] | None = None
    required_subjects: dict[str, Any] | list[Any] | None = None
    atas_required: bool | None = None
    interview_required: bool | None = None
    notes: str | None = None
    last_verified_at: datetime | None = None
    source_url: str | None = None

class ProgramRequirementUpdate(BaseModel):
    program_id: int | None = None
    min_ielts: Decimal | None = None
    min_toefl: int | None = None
    min_gpa: Decimal | None = None
    required_documents: dict[str, Any] | list[Any] | None = None
    english_language_required: bool | None = None
    min_ielts_component: Decimal | None = None
    min_degree_class: str | None = None
    min_ucas_points: int | None = None
    accepted_qualifications: dict[str, Any] | list[Any] | None = None
    required_subjects: dict[str, Any] | list[Any] | None = None
    atas_required: bool | None = None
    interview_required: bool | None = None
    notes: str | None = None
    last_verified_at: datetime | None = None
    source_url: str | None = None

class ProgramRequirementOut(BaseModel):
    id: int
    program_id: int
    min_ielts: Decimal | None
    min_toefl: int | None
    min_gpa: Decimal | None
    required_documents: dict[str, Any] | list[Any] | None
    english_language_required: bool | None

class ProgramRequirementListResponse(BaseModel):
    page: int
    limit: int
    total: int
    program_requirements: list[ProgramRequirementOut]
