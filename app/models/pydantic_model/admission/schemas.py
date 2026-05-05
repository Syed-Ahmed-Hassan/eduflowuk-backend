from datetime import date, datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, EmailStr

class AdmissionCreate(BaseModel):
    university_id: int
    application_process: str | None = None
    entry_requirements: str | None = None
    visa_requirements: str | None = None
    application_fee: Decimal | None = None

class AdmissionUpdate(BaseModel):
    university_id: int | None = None
    application_process: str | None = None
    entry_requirements: str | None = None
    visa_requirements: str | None = None
    application_fee: Decimal | None = None

class AdmissionOut(BaseModel):
    id: int
    university_id: int
    application_process: str | None
    entry_requirements: str | None
    visa_requirements: str | None
    application_fee: Decimal | None

class AdmissionListResponse(BaseModel):
    page: int
    limit: int
    total: int
    admissions: list[AdmissionOut]
