from datetime import date, datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, EmailStr

class ContactCreate(BaseModel):
    university_id: int
    department: str | None = None
    email: EmailStr | None = None
    phone: str | None = None

class ContactUpdate(BaseModel):
    university_id: int | None = None
    department: str | None = None
    email: EmailStr | None = None
    phone: str | None = None

class ContactOut(BaseModel):
    id: int
    university_id: int
    department: str | None
    email: EmailStr | None
    phone: str | None

class ContactListResponse(BaseModel):
    page: int
    limit: int
    total: int
    contacts: list[ContactOut]
