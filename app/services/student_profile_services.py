from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import StudentProfile
from app.utils.crud_helpers import serialize_model
from app.utils.permissions import require_student


def _empty_profile(user_uuid: str) -> dict:
    return {
        "user_uuid": user_uuid,
        "nationality": None,
        "country_of_residence": None,
        "region": None,
        "fee_status": "unsure",
        "needs_visa": None,
        "target_level": None,
        "target_intake": None,
        "subject_interests": [],
        "budget_total": None,
        "budget_currency": "GBP",
        "qualifications": [],
        "english_tests": [],
        "study_gap_months": None,
        "previous_visa_refusal": None,
    }


def get_my_profile_service(db: Session, user_info: dict):
    require_student(user_info)
    item = db.query(StudentProfile).filter(StudentProfile.user_uuid == user_info["uuid"]).first()
    return {
        "status": True,
        "message": "Student profile fetched successfully",
        "student_profile": serialize_model(item) if item else _empty_profile(user_info["uuid"]),
    }


def update_my_profile_service(request: dict, db: Session, user_info: dict):
    require_student(user_info)
    item = db.query(StudentProfile).filter(StudentProfile.user_uuid == user_info["uuid"]).first()
    if item is None:
        item = StudentProfile(user_uuid=user_info["uuid"])
        db.add(item)
    for key, value in request.items():
        if hasattr(item, key):
            if key in {"qualifications", "english_tests"} and value is not None:
                value = [entry if isinstance(entry, dict) else entry for entry in value]
            setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return {
        "status": True,
        "message": "Student profile saved successfully",
        "student_profile": serialize_model(item),
    }


def load_profile_payload(db: Session, user_info: dict | None, body_profile: dict | None) -> dict:
    if body_profile:
        return body_profile
    if user_info:
        item = db.query(StudentProfile).filter(StudentProfile.user_uuid == user_info.get("uuid")).first()
        if item:
            return serialize_model(item)
    raise HTTPException(status_code=422, detail="student_profile is required")
