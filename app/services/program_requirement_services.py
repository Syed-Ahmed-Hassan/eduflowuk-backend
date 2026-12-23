from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import ProgramRequirement
from app.utils.catalog import apply_updates, ensure_program, list_response, paginate_query, require_child_write
from app.utils.program_requirement_utils import serialize_program_requirement


def create_program_requirement_service(request: dict, db: Session, user_info: dict | None = None):
    program = ensure_program(db, request["program_id"])
    require_child_write(db, user_info, program.university_id)
    item = ProgramRequirement(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Program Requirement created successfully", "program_requirement": serialize_program_requirement(item)}


def get_all_program_requirement_service(db: Session, page: int = 1, limit: int = 10, user_info: dict | None = None, program_id: int | None = None):
    query = db.query(ProgramRequirement)
    if program_id is not None:
        query = query.filter(ProgramRequirement.program_id == program_id)
    page, limit, total, items = paginate_query(query, page, limit, ProgramRequirement.id.desc())
    return list_response("Program Requirement list fetched successfully", page, limit, total, "program_requirements", items)


def get_program_requirement_details_service(program_requirement_id: int, db: Session, user_info: dict | None = None):
    item = db.query(ProgramRequirement).filter(ProgramRequirement.id == program_requirement_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Program Requirement not found")
    return {"status": True, "message": "Program Requirement details fetched successfully", "program_requirement": serialize_program_requirement(item)}


def update_program_requirement_service(program_requirement_id: int, request: dict, db: Session, user_info: dict | None = None):
    item = db.query(ProgramRequirement).filter(ProgramRequirement.id == program_requirement_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Program Requirement not found")
    program = ensure_program(db, item.program_id)
    require_child_write(db, user_info, program.university_id)
    if "program_id" in request:
        new_program = ensure_program(db, request["program_id"])
        require_child_write(db, user_info, new_program.university_id)
    apply_updates(item, request)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Program Requirement updated successfully", "program_requirement": serialize_program_requirement(item)}


def delete_program_requirement_service(program_requirement_id: int, db: Session, user_info: dict | None = None):
    item = db.query(ProgramRequirement).filter(ProgramRequirement.id == program_requirement_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Program Requirement not found")
    program = ensure_program(db, item.program_id)
    require_child_write(db, user_info, program.university_id)
    db.delete(item)
    db.commit()
    return {"status": True, "message": "Program Requirement deleted successfully"}
