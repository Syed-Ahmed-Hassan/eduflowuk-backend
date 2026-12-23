from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload

from app.models.database_model import Enquiry, EnquiryMessage, StudentProfile, User
from app.utils.catalog import ensure_university, paginate_query, require_child_write
from app.utils.crud_helpers import serialize_model
from app.utils.permissions import is_platform_admin, require_student, require_verified_email, staff_university_ids


def _serialize_enquiry(db: Session, item: Enquiry, viewer: dict, include_profile: bool) -> dict:
    data = serialize_model(item)
    data["messages"] = [serialize_model(message) for message in item.messages]
    author = db.query(User).filter(User.uuid == item.user_uuid).first()
    data["student_name"] = author.full_name if author else None
    if include_profile and item.share_profile:
        profile = db.query(StudentProfile).filter(StudentProfile.user_uuid == item.user_uuid).first()
        data["shared_profile"] = serialize_model(profile) if profile else None
    else:
        data["shared_profile"] = None
    _ = viewer
    return data


def create_enquiry_service(payload: dict, db: Session, user_info: dict):
    require_student(user_info)
    require_verified_email(user_info)
    ensure_university(db, payload["university_id"])
    item = Enquiry(
        user_uuid=user_info["uuid"],
        university_id=payload["university_id"],
        program_id=payload.get("program_id"),
        subject=payload["subject"],
        share_profile=payload.get("share_profile", False),
        status="new",
    )
    db.add(item)
    db.flush()
    db.add(EnquiryMessage(enquiry_id=item.id, author_uuid=user_info["uuid"], message=payload["message"]))
    db.commit()
    item = db.query(Enquiry).options(joinedload(Enquiry.messages)).filter(Enquiry.id == item.id).first()
    return {"status": True, "message": "Enquiry sent successfully", "enquiry": _serialize_enquiry(db, item, user_info, True)}


def get_my_enquiries_service(db: Session, user_info: dict, page: int = 1, limit: int = 10):
    require_student(user_info)
    query = db.query(Enquiry).options(joinedload(Enquiry.messages)).filter(Enquiry.user_uuid == user_info["uuid"])
    page, limit, total, items = paginate_query(query, page, limit, Enquiry.id.desc())
    return {
        "status": True,
        "message": "Enquiries fetched successfully",
        "page": page,
        "limit": limit,
        "total": total,
        "enquiries": [_serialize_enquiry(db, item, user_info, True) for item in items],
    }


def get_university_enquiries_service(db: Session, user_info: dict, university_id: int, status: str | None = None, page: int = 1, limit: int = 10):
    require_child_write(db, user_info, university_id)
    query = db.query(Enquiry).options(joinedload(Enquiry.messages)).filter(Enquiry.university_id == university_id)
    if status:
        query = query.filter(Enquiry.status == status)
    page, limit, total, items = paginate_query(query, page, limit, Enquiry.id.desc())
    return {
        "status": True,
        "message": "University enquiries fetched successfully",
        "page": page,
        "limit": limit,
        "total": total,
        "enquiries": [_serialize_enquiry(db, item, user_info, True) for item in items],
    }


def reply_enquiry_service(enquiry_id: int, message: str, db: Session, user_info: dict):
    item = db.query(Enquiry).options(joinedload(Enquiry.messages)).filter(Enquiry.id == enquiry_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Enquiry not found")
    is_author = item.user_uuid == user_info.get("uuid")
    is_staff = is_platform_admin(user_info) or item.university_id in staff_university_ids(db, user_info)
    if not (is_author or is_staff):
        raise HTTPException(status_code=403, detail="Not allowed to reply to this enquiry")
    db.add(EnquiryMessage(enquiry_id=item.id, author_uuid=user_info["uuid"], message=message))
    if is_staff:
        item.status = "answered"
    db.commit()
    item = db.query(Enquiry).options(joinedload(Enquiry.messages)).filter(Enquiry.id == enquiry_id).first()
    return {"status": True, "message": "Reply sent successfully", "enquiry": _serialize_enquiry(db, item, user_info, True)}


def update_enquiry_status_service(enquiry_id: int, status: str, db: Session, user_info: dict):
    item = db.query(Enquiry).filter(Enquiry.id == enquiry_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Enquiry not found")
    require_child_write(db, user_info, item.university_id)
    item.status = status
    db.commit()
    return {"status": True, "message": "Enquiry status updated successfully"}
