from datetime import date, datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, EmailStr

class ReviewCreate(BaseModel):
    student_id: int | None = None
    university_id: int
    rating: int | None = None
    review_text: str | None = None

class ReviewUpdate(BaseModel):
    student_id: int | None = None
    university_id: int | None = None
    rating: int | None = None
    review_text: str | None = None

class ReviewOut(BaseModel):
    id: int
    created_at: datetime
    student_id: int | None
    university_id: int
    rating: int | None
    review_text: str | None

class ReviewListResponse(BaseModel):
    page: int
    limit: int
    total: int
    reviews: list[ReviewOut]
