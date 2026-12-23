from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import Faculty
from app.utils.catalog import apply_updates, ensure_university, list_response, paginate_query, require_child_write
from app.utils.faculty_utils import serialize_faculty


def create_faculty_service(request: dict, db: Session, user_info: dict | None = None):
    ensure_university(db, request["university_id"])
    require_child_write(db, user_info, request["university_id"])
    item = Faculty(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Faculty created successfully", "faculty": serialize_faculty(item)}


def get_all_faculty_service(db: Session, page: int = 1, limit: int = 10, user_info: dict | None = None, university_id: int | None = None):
    query = db.query(Faculty)
    if university_id is not None:
        query = query.filter(Faculty.university_id == university_id)
    page, limit, total, items = paginate_query(query, page, limit, Faculty.id.desc())
    return list_response("Faculty list fetched successfully", page, limit, total, "facultys", items)


def get_faculty_details_service(faculty_id: int, db: Session, user_info: dict | None = None):
    item = db.query(Faculty).filter(Faculty.id == faculty_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Faculty not found")
    return {"status": True, "message": "Faculty details fetched successfully", "faculty": serialize_faculty(item)}


def update_faculty_service(faculty_id: int, request: dict, db: Session, user_info: dict | None = None):
    item = db.query(Faculty).filter(Faculty.id == faculty_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Faculty not found")
    require_child_write(db, user_info, item.university_id)
    if "university_id" in request:
        ensure_university(db, request["university_id"])
        require_child_write(db, user_info, request["university_id"])
    apply_updates(item, request)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Faculty updated successfully", "faculty": serialize_faculty(item)}


def delete_faculty_service(faculty_id: int, db: Session, user_info: dict | None = None):
    item = db.query(Faculty).filter(Faculty.id == faculty_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Faculty not found")
    require_child_write(db, user_info, item.university_id)
    db.delete(item)
    db.commit()
    return {"status": True, "message": "Faculty deleted successfully"}
