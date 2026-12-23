from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=255)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    user_role_id: int | None = Field(default=2, description="Ignored. Public signup always creates a student.")


class SignupRequest(UserCreate):
    pass


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class TokenRequest(BaseModel):
    token: str = Field(min_length=8)


class PasswordResetRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str = Field(min_length=8)
    new_password: str = Field(min_length=8, max_length=128)


class DeleteAccountRequest(BaseModel):
    password: str = Field(min_length=8, max_length=128)


class UserOut(BaseModel):
    uuid: str
    full_name: str
    email: EmailStr
    role_id: int
    role_name: str
    is_active: bool
    email_verified: bool = False
    created_at: datetime


class UserListResponse(BaseModel):
    page: int
    limit: int
    total: int
    users: list[UserOut]
