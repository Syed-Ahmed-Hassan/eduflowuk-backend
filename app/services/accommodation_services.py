from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import Accommodation
from app.utils.accommodation_utils import serialize_accommodation
from app.utils.catalog import apply_updates, ensure_university, list_response, paginate_query, require_child_write


def create_accommodation_service(request: dict, db: Session, user_info: dict | None = None):
    ensure_university(db, request["university_id"])
    require_child_write(db, user_info, request["university_id"])
    item = Accommodation(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Accommodation created successfully", "accommodation": serialize_accommodation(item)}


def get_all_accommodation_service(db: Session, page: int = 1, limit: int = 10, user_info: dict | None = None, university_id: int | None = None):
    query = db.query(Accommodation)
    if university_id is not None:
        query = query.filter(Accommodation.university_id == university_id)
    page, limit, total, items = paginate_query(query, page, limit, Accommodation.id.desc())
    return list_response("Accommodation list fetched successfully", page, limit, total, "accommodations", items)


def get_accommodation_details_service(accommodation_id: int, db: Session, user_info: dict | None = None):
    item = db.query(Accommodation).filter(Accommodation.id == accommodation_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Accommodation not found")
    return {"status": True, "message": "Accommodation details fetched successfully", "accommodation": serialize_accommodation(item)}


def update_accommodation_service(accommodation_id: int, request: dict, db: Session, user_info: dict | None = None):
    item = db.query(Accommodation).filter(Accommodation.id == accommodation_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Accommodation not found")
    require_child_write(db, user_info, item.university_id)
    apply_updates(item, request)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Accommodation updated successfully", "accommodation": serialize_accommodation(item)}


def delete_accommodation_service(accommodation_id: int, db: Session, user_info: dict | None = None):
    item = db.query(Accommodation).filter(Accommodation.id == accommodation_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Accommodation not found")
    require_child_write(db, user_info, item.university_id)
    db.delete(item)
    db.commit()
    return {"status": True, "message": "Accommodation deleted successfully"}
