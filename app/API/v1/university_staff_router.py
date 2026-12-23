from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.platform_schemas import AcceptInviteRequest, InviteStaffRequest
from app.services.staff_services import (
    accept_invite_service,
    get_all_university_staff_service,
    get_my_universities_service,
    invite_staff_service,
    remove_staff_service,
)
from app.utils.current_user import get_current_user

router = APIRouter(prefix="/api/university_staff", tags=["University Staff"])


@router.post("/invite_staff")
def invite_staff(request: InviteStaffRequest, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return invite_staff_service(request.university_id, request.email, db, user_info)


@router.post("/accept_invite")
def accept_invite(request: AcceptInviteRequest, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return accept_invite_service(request.token, db, user_info)


@router.get("/get_my_universities")
def get_my_universities(db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return get_my_universities_service(db, user_info)


@router.get("/get_all_university_staff")
def get_all_university_staff(page: int = 1, limit: int = 10, university_id: int | None = None, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return get_all_university_staff_service(db, user_info, page, limit, university_id)


@router.delete("/remove_staff")
def remove_staff(university_staff_id: int, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return remove_staff_service(university_staff_id, db, user_info)
