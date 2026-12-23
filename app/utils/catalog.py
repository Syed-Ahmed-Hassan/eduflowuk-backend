from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import Faculty, Program, University
from app.utils.crud_helpers import serialize_model
from app.utils.permissions import require_university_write


def apply_updates(item, request: dict) -> None:
    for key, value in request.items():
        if hasattr(item, key):
            setattr(item, key, value)


def ensure_university(db: Session, university_id: int) -> University:
    university = db.query(University).filter(University.id == university_id).first()
    if university is None:
        raise HTTPException(status_code=404, detail="University not found")
    return university


def ensure_faculty_for_university(db: Session, faculty_id: int | None, university_id: int) -> None:
    if faculty_id is None:
        return
    faculty = db.query(Faculty).filter(Faculty.id == faculty_id).first()
    if faculty is None:
        raise HTTPException(status_code=404, detail="Faculty not found")
    if faculty.university_id != university_id:
        raise HTTPException(status_code=422, detail="Faculty does not belong to this university")


def ensure_program(db: Session, program_id: int) -> Program:
    program = db.query(Program).filter(Program.id == program_id).first()
    if program is None:
        raise HTTPException(status_code=404, detail="Program not found")
    return program


def list_response(message: str, page: int, limit: int, total: int, key: str, items: list) -> dict:
    return {
        "status": True,
        "message": message,
        "page": page,
        "limit": limit,
        "total": total,
        key: [serialize_model(item) for item in items],
    }


def paginate_query(query, page: int, limit: int, order_by):
    page = max(page, 1)
    limit = min(max(limit, 1), 100)
    total = query.count()
    items = query.order_by(order_by).offset((page - 1) * limit).limit(limit).all()
    return page, limit, total, items


def university_id_for_program(db: Session, program_id: int) -> int:
    return ensure_program(db, program_id).university_id


def require_child_write(db: Session, user_info: dict | None, university_id: int) -> None:
    require_university_write(db, user_info, university_id)
