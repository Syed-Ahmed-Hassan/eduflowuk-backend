from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import Scholarship
from app.utils.catalog import apply_updates, ensure_university, list_response, paginate_query, require_child_write
from app.utils.scholarship_utils import serialize_scholarship


def create_scholarship_service(request: dict, db: Session, user_info: dict | None = None):
    ensure_university(db, request["university_id"])
    require_child_write(db, user_info, request["university_id"])
    item = Scholarship(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Scholarship created successfully", "scholarship": serialize_scholarship(item)}


def get_all_scholarship_service(db: Session, page: int = 1, limit: int = 10, user_info: dict | None = None, university_id: int | None = None):
    query = db.query(Scholarship)
    if university_id is not None:
        query = query.filter(Scholarship.university_id == university_id)
    page, limit, total, items = paginate_query(query, page, limit, Scholarship.id.desc())
    return list_response("Scholarship list fetched successfully", page, limit, total, "scholarships", items)


def get_scholarship_details_service(scholarship_id: int, db: Session, user_info: dict | None = None):
    item = db.query(Scholarship).filter(Scholarship.id == scholarship_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Scholarship not found")
    return {"status": True, "message": "Scholarship details fetched successfully", "scholarship": serialize_scholarship(item)}


def update_scholarship_service(scholarship_id: int, request: dict, db: Session, user_info: dict | None = None):
    item = db.query(Scholarship).filter(Scholarship.id == scholarship_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Scholarship not found")
    require_child_write(db, user_info, item.university_id)
    apply_updates(item, request)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Scholarship updated successfully", "scholarship": serialize_scholarship(item)}


def delete_scholarship_service(scholarship_id: int, db: Session, user_info: dict | None = None):
    item = db.query(Scholarship).filter(Scholarship.id == scholarship_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Scholarship not found")
    require_child_write(db, user_info, item.university_id)
    db.delete(item)
    db.commit()
    return {"status": True, "message": "Scholarship deleted successfully"}
