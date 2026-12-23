from typing import Optional

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.auth.schemas import (
    DeleteAccountRequest,
    LoginRequest,
    PasswordResetRequest,
    ResetPasswordRequest,
    TokenRequest,
    UserCreate,
)
from app.services.auth_services import (
    delete_my_account_service,
    export_my_data_service,
    get_all_users_service,
    get_user_details_service,
    login_user_service,
    request_password_reset_service,
    resend_verification_service,
    reset_password_service,
    signup_user_service,
    verify_email_service,
)
from app.utils.current_user import get_current_user
from app.utils.rate_limit import enforce_rate_limit


router = APIRouter(prefix="/api/user", tags=["User Operations"])


@router.post("/signup")
def signup_user(request: UserCreate, http_request: Request, db: Session = Depends(get_db)):
    enforce_rate_limit(http_request, "signup")
    return signup_user_service(request, db, None)


@router.post("/login")
def login_user(request: LoginRequest, http_request: Request, db: Session = Depends(get_db)):
    enforce_rate_limit(http_request, "login")
    return login_user_service(request, db)


@router.get("/get_all_auth_users")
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


@router.get("/get_auth_details")
def get_user_details(
    uuid: str,
    db: Session = Depends(get_db),
    user_info: dict = Depends(get_current_user),
):
    return get_user_details_service(uuid, db, user_info)


@router.post("/verify_email")
def verify_email(request: TokenRequest, db: Session = Depends(get_db)):
    return verify_email_service(request.token, db)


@router.post("/resend_verification")
def resend_verification(
    db: Session = Depends(get_db),
    user_info: dict = Depends(get_current_user),
):
    return resend_verification_service(user_info, db)


@router.post("/request_password_reset")
def request_password_reset(
    request: PasswordResetRequest,
    http_request: Request,
    db: Session = Depends(get_db),
):
    enforce_rate_limit(http_request, "password_reset")
    return request_password_reset_service(request.email, db)


@router.post("/reset_password")
def reset_password(
    request: ResetPasswordRequest,
    http_request: Request,
    db: Session = Depends(get_db),
):
    enforce_rate_limit(http_request, "password_reset")
    return reset_password_service(request.token, request.new_password, db)


@router.get("/export_my_data")
def export_my_data(
    db: Session = Depends(get_db),
    user_info: dict = Depends(get_current_user),
):
    return export_my_data_service(user_info, db)


@router.delete("/delete_my_account")
def delete_my_account(
    request: DeleteAccountRequest,
    db: Session = Depends(get_db),
    user_info: dict = Depends(get_current_user),
):
    return delete_my_account_service(request.password, user_info, db)
