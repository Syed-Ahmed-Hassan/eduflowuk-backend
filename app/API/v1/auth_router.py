from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.auth.schemas import LoginRequest, UserCreate
from app.services.auth_services import (
    get_all_users_service,
    get_user_details_service,
    login_user_service,
    signup_user_service,
)
from app.utils.current_user import get_current_user


router = APIRouter(prefix="/api/user", tags=["User Operations"])


@router.post("/signup")
def signup_user(
    request: UserCreate,
    db: Session = Depends(get_db),
):
    return signup_user_service(request, db, None)


@router.post("/login")
def login_user(request: LoginRequest, db: Session = Depends(get_db)):
    return login_user_service(request, db)


@router.get("/get_all_users")
def get_all_users(
    page: int = 1,
    limit: int = 10,
    search: Optional[str] = None,
    filter: str = Query("all"),
    db: Session = Depends(get_db),
    user_info: dict = Depends(get_current_user),
):
    _ = filter
    return get_all_users_service(user_info, db, page, limit, search)


@router.get("/get_user_details/{user_id}")
def get_user_details(
    user_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(get_current_user),
):
    return get_user_details_service(user_id, db, user_info)
