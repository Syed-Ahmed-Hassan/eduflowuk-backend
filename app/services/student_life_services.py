from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import StudentLife
from app.utils.catalog import apply_updates, ensure_university, list_response, paginate_query, require_child_write
from app.utils.student_life_utils import serialize_student_life


def create_student_life_service(request: dict, db: Session, user_info: dict | None = None):
    ensure_university(db, request["university_id"])
    require_child_write(db, user_info, request["university_id"])
    item = StudentLife(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Student Life created successfully", "student_life": serialize_student_life(item)}


def get_all_student_life_service(db: Session, page: int = 1, limit: int = 10, user_info: dict | None = None, university_id: int | None = None):
    query = db.query(StudentLife)
    if university_id is not None:
        query = query.filter(StudentLife.university_id == university_id)
    page, limit, total, items = paginate_query(query, page, limit, StudentLife.id.desc())
    return list_response("Student Life list fetched successfully", page, limit, total, "student_lifes", items)


def get_student_life_details_service(student_life_id: int, db: Session, user_info: dict | None = None):
    item = db.query(StudentLife).filter(StudentLife.id == student_life_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Student Life not found")
    return {"status": True, "message": "Student Life details fetched successfully", "student_life": serialize_student_life(item)}


def update_student_life_service(student_life_id: int, request: dict, db: Session, user_info: dict | None = None):
    item = db.query(StudentLife).filter(StudentLife.id == student_life_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Student Life not found")
    require_child_write(db, user_info, item.university_id)
    apply_updates(item, request)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Student Life updated successfully", "student_life": serialize_student_life(item)}


def delete_student_life_service(student_life_id: int, db: Session, user_info: dict | None = None):
    item = db.query(StudentLife).filter(StudentLife.id == student_life_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Student Life not found")
    require_child_write(db, user_info, item.university_id)
    db.delete(item)
    db.commit()
    return {"status": True, "message": "Student Life deleted successfully"}
