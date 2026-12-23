from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload

from app.models.database_model import University, UniversityStaff, User, UserRole
from app.utils.catalog import ensure_university, paginate_query
from app.utils.crud_helpers import serialize_model
from app.utils.email_utils import send_email
from app.utils.permissions import ROLE_UNIVERSITY_ADMIN, require_platform_admin, require_staff
from app.utils.token_utils import consume_auth_token, create_auth_token
from app.utils.university_utils import serialize_university


def invite_staff_service(university_id: int, email: str, db: Session, user_info: dict):
    require_platform_admin(user_info)
    ensure_university(db, university_id)
    token = create_auth_token(db, "staff_invite", email=email, university_id=university_id, hours=72)
    send_email(email, "EduFlow staff invite", f"Use this token to accept your staff invite: {token}")
    return {"status": True, "message": "Staff invite sent"}


def accept_invite_service(token: str, db: Session, user_info: dict):
    record = consume_auth_token(db, token, "staff_invite")
    if record is None:
        raise HTTPException(status_code=400, detail="Invalid or expired invite token")
    if record.email and record.email.lower() != user_info.get("email", "").lower():
        raise HTTPException(status_code=403, detail="This invite was sent to a different email")

    user = db.query(User).filter(User.uuid == user_info["uuid"]).first()
    role = db.query(UserRole).filter(UserRole.id == ROLE_UNIVERSITY_ADMIN).first()
    if user is None or role is None:
        raise HTTPException(status_code=404, detail="User or role not found")
    user.role_id = role.id

    existing = (
        db.query(UniversityStaff)
        .filter(UniversityStaff.university_id == record.university_id, UniversityStaff.user_uuid == user.uuid)
        .first()
    )
    if existing is None:
        db.add(UniversityStaff(university_id=record.university_id, user_uuid=user.uuid))
    db.commit()
    return {"status": True, "message": "Invite accepted"}


def get_my_universities_service(db: Session, user_info: dict):
    require_staff(user_info)
    ids = [
        row.university_id
        for row in db.query(UniversityStaff).filter(UniversityStaff.user_uuid == user_info["uuid"]).all()
    ]
    universities = db.query(University).filter(University.id.in_(ids)).all() if ids else []
    return {
        "status": True,
        "message": "Staff universities fetched successfully",
        "universities": [serialize_university(item) for item in universities],
    }


def get_all_university_staff_service(db: Session, user_info: dict, page: int = 1, limit: int = 10, university_id: int | None = None):
    require_platform_admin(user_info)
    query = db.query(UniversityStaff)
    if university_id is not None:
        query = query.filter(UniversityStaff.university_id == university_id)
    page, limit, total, items = paginate_query(query, page, limit, UniversityStaff.id.desc())
    payload = []
    for item in items:
        user = db.query(User).options(joinedload(User.role)).filter(User.uuid == item.user_uuid).first()
        row = serialize_model(item)
        row["email"] = user.email if user else None
        row["full_name"] = user.full_name if user else None
        payload.append(row)
    return {
        "status": True,
        "message": "University staff fetched successfully",
        "page": page,
        "limit": limit,
        "total": total,
        "university_staff": payload,
    }


def remove_staff_service(university_staff_id: int, db: Session, user_info: dict):
    require_platform_admin(user_info)
    item = db.query(UniversityStaff).filter(UniversityStaff.id == university_staff_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="University staff not found")
    db.delete(item)
    db.commit()
    return {"status": True, "message": "Staff removed successfully"}
