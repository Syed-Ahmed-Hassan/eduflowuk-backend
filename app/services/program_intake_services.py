from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import Notification, Program, ProgramIntake, Shortlist
from app.utils.catalog import apply_updates, ensure_program, list_response, paginate_query, require_child_write
from app.utils.crud_helpers import serialize_model


def _notify_deadline_change(db: Session, program_id: int) -> None:
    user_ids = [row.user_uuid for row in db.query(Shortlist).filter(Shortlist.program_id == program_id).all()]
    for user_uuid in user_ids:
        db.add(
            Notification(
                user_uuid=user_uuid,
                title="Course deadline changed",
                message="A course on your shortlist has a new deadline. Check the course page.",
                kind="deadline_change",
                related_id=program_id,
            )
        )


def create_program_intake_service(request: dict, db: Session, user_info: dict | None = None):
    program = ensure_program(db, request["program_id"])
    require_child_write(db, user_info, program.university_id)
    item = ProgramIntake(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Program intake created successfully", "program_intake": serialize_model(item)}


def get_all_program_intake_service(db: Session, page: int = 1, limit: int = 10, program_id: int | None = None):
    query = db.query(ProgramIntake)
    if program_id is not None:
        query = query.filter(ProgramIntake.program_id == program_id)
    page, limit, total, items = paginate_query(query, page, limit, ProgramIntake.id.desc())
    return list_response("Program intake list fetched successfully", page, limit, total, "program_intakes", items)


def get_program_intake_details_service(program_intake_id: int, db: Session):
    item = db.query(ProgramIntake).filter(ProgramIntake.id == program_intake_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Program intake not found")
    return {"status": True, "message": "Program intake details fetched successfully", "program_intake": serialize_model(item)}


def update_program_intake_service(program_intake_id: int, request: dict, db: Session, user_info: dict | None = None):
    item = db.query(ProgramIntake).filter(ProgramIntake.id == program_intake_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Program intake not found")
    program = ensure_program(db, item.program_id)
    require_child_write(db, user_info, program.university_id)
    deadline_fields = {
        "application_deadline_home",
        "application_deadline_international",
        "document_deadline_international",
        "deposit_deadline_international",
    }
    changed = any(field in request and request[field] != getattr(item, field) for field in deadline_fields)
    apply_updates(item, request)
    if changed:
        _notify_deadline_change(db, item.program_id)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Program intake updated successfully", "program_intake": serialize_model(item)}


def delete_program_intake_service(program_intake_id: int, db: Session, user_info: dict | None = None):
    item = db.query(ProgramIntake).filter(ProgramIntake.id == program_intake_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Program intake not found")
    program = db.query(Program).filter(Program.id == item.program_id).first()
    if program:
        require_child_write(db, user_info, program.university_id)
    db.delete(item)
    db.commit()
    return {"status": True, "message": "Program intake deleted successfully"}
