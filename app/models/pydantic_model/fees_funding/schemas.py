from datetime import date, datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, EmailStr

class FeesFundingCreate(BaseModel):
    university_id: int
    avg_tuition_min: Decimal | None = None
    avg_tuition_max: Decimal | None = None
    living_cost_estimate: Decimal | None = None
    loan_options: str | None = None
    funding_options: str | None = None

class FeesFundingUpdate(BaseModel):
    university_id: int | None = None
    avg_tuition_min: Decimal | None = None
    avg_tuition_max: Decimal | None = None
    living_cost_estimate: Decimal | None = None
    loan_options: str | None = None
    funding_options: str | None = None

class FeesFundingOut(BaseModel):
    id: int
    university_id: int
    avg_tuition_min: Decimal | None
    avg_tuition_max: Decimal | None
    living_cost_estimate: Decimal | None
    loan_options: str | None
    funding_options: str | None

class FeesFundingListResponse(BaseModel):
    page: int
    limit: int
    total: int
    fees_funding: list[FeesFundingOut]
