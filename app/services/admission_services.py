from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import Admission
from app.utils.admission_utils import serialize_admission
from app.utils.catalog import apply_updates, ensure_university, list_response, paginate_query, require_child_write


def create_admission_service(request: dict, db: Session, user_info: dict | None = None):
    ensure_university(db, request["university_id"])
    require_child_write(db, user_info, request["university_id"])
    item = Admission(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Admission created successfully", "admission": serialize_admission(item)}


def get_all_admission_service(db: Session, page: int = 1, limit: int = 10, user_info: dict | None = None, university_id: int | None = None):
    query = db.query(Admission)
    if university_id is not None:
        query = query.filter(Admission.university_id == university_id)
    page, limit, total, items = paginate_query(query, page, limit, Admission.id.desc())
    return list_response("Admission list fetched successfully", page, limit, total, "admissions", items)


def get_admission_details_service(admission_id: int, db: Session, user_info: dict | None = None):
    item = db.query(Admission).filter(Admission.id == admission_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Admission not found")
    return {"status": True, "message": "Admission details fetched successfully", "admission": serialize_admission(item)}


def update_admission_service(admission_id: int, request: dict, db: Session, user_info: dict | None = None):
    item = db.query(Admission).filter(Admission.id == admission_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Admission not found")
    require_child_write(db, user_info, item.university_id)
    apply_updates(item, request)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Admission updated successfully", "admission": serialize_admission(item)}


def delete_admission_service(admission_id: int, db: Session, user_info: dict | None = None):
    item = db.query(Admission).filter(Admission.id == admission_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Admission not found")
    require_child_write(db, user_info, item.university_id)
    db.delete(item)
    db.commit()
    return {"status": True, "message": "Admission deleted successfully"}
