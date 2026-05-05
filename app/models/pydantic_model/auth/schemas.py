from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=255)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    user_role_id: int = Field(description="Role ID (1=student, 2=university_admin)")


class SignupRequest(UserCreate):
    pass


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserOut(BaseModel):
    uuid: str
    full_name: str
    email: EmailStr
    role_id: int
    role_name: str
    is_active: bool
    created_at: datetime


class UserListResponse(BaseModel):
    page: int
    limit: int
    total: int
    users: list[UserOut]
