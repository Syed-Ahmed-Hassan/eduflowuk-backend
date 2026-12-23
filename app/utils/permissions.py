from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import University, UniversityStaff

ROLE_UNIVERSITY_ADMIN = 1
ROLE_STUDENT = 2
ROLE_PLATFORM_ADMIN = 3


def is_platform_admin(user_info: dict | None) -> bool:
    return bool(user_info) and user_info.get("role_id") == ROLE_PLATFORM_ADMIN


def is_university_admin(user_info: dict | None) -> bool:
    return bool(user_info) and user_info.get("role_id") == ROLE_UNIVERSITY_ADMIN


def is_student(user_info: dict | None) -> bool:
    return bool(user_info) and user_info.get("role_id") == ROLE_STUDENT


def require_authenticated(user_info: dict | None) -> dict:
    if not user_info:
        raise HTTPException(status_code=401, detail="Authorization token missing")
    return user_info


def require_platform_admin(user_info: dict | None) -> dict:
    user_info = require_authenticated(user_info)
    if not is_platform_admin(user_info):
        raise HTTPException(status_code=403, detail="Platform admin access required")
    return user_info


def require_student(user_info: dict | None) -> dict:
    user_info = require_authenticated(user_info)
    if not is_student(user_info):
        raise HTTPException(status_code=403, detail="Student access required")
    return user_info


def require_verified_email(user_info: dict | None) -> dict:
    user_info = require_authenticated(user_info)
    if not user_info.get("email_verified"):
        raise HTTPException(status_code=403, detail="Verify your email before using this feature")
    return user_info


def staff_university_ids(db: Session, user_info: dict) -> list[int]:
    rows = (
        db.query(UniversityStaff.university_id)
        .filter(UniversityStaff.user_uuid == user_info.get("uuid"))
        .all()
    )
    return [row[0] for row in rows]


def require_staff(user_info: dict | None) -> dict:
    user_info = require_authenticated(user_info)
    if not (is_university_admin(user_info) or is_platform_admin(user_info)):
        raise HTTPException(status_code=403, detail="Staff access required")
    return user_info


def require_university_write(db: Session, user_info: dict | None, university_id: int) -> dict:
    user_info = require_staff(user_info)
    university = db.query(University).filter(University.id == university_id).first()
    if university is None:
        raise HTTPException(status_code=404, detail="University not found")
    if is_platform_admin(user_info):
        return user_info
    if university_id not in staff_university_ids(db, user_info):
        raise HTTPException(status_code=403, detail="You can only manage your own university")
    return user_info


def require_university_staff_or_admin(db: Session, user_info: dict | None, university_id: int) -> dict:
    return require_university_write(db, user_info, university_id)
