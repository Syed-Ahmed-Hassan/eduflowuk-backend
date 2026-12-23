from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import AnalyticsEvent, Program, Shortlist
from app.utils.crud_helpers import serialize_model
from app.utils.permissions import require_student


def add_program_service(program_id: int, note: str | None, db: Session, user_info: dict):
    require_student(user_info)
    program = db.query(Program).filter(Program.id == program_id).first()
    if program is None:
        raise HTTPException(status_code=404, detail="Program not found")
    item = (
        db.query(Shortlist)
        .filter(Shortlist.user_uuid == user_info["uuid"], Shortlist.program_id == program_id)
        .first()
    )
    if item is None:
        item = Shortlist(user_uuid=user_info["uuid"], program_id=program_id, note=note)
        db.add(item)
        db.add(AnalyticsEvent(event_type="shortlist", university_id=program.university_id, program_id=program_id, user_uuid=user_info["uuid"]))
        db.commit()
        db.refresh(item)
    elif note is not None:
        item.note = note
        db.commit()
        db.refresh(item)
    return {"status": True, "message": "Program added to shortlist", "shortlist_item": serialize_model(item)}


def get_my_shortlist_service(db: Session, user_info: dict):
    require_student(user_info)
    items = db.query(Shortlist).filter(Shortlist.user_uuid == user_info["uuid"]).order_by(Shortlist.id.desc()).all()
    return {
        "status": True,
        "message": "Shortlist fetched successfully",
        "shortlist": [serialize_model(item) for item in items],
    }


def remove_program_service(program_id: int, db: Session, user_info: dict):
    require_student(user_info)
    item = (
        db.query(Shortlist)
        .filter(Shortlist.user_uuid == user_info["uuid"], Shortlist.program_id == program_id)
        .first()
    )
    if item is None:
        raise HTTPException(status_code=404, detail="Shortlist item not found")
    db.delete(item)
    db.commit()
    return {"status": True, "message": "Program removed from shortlist"}
