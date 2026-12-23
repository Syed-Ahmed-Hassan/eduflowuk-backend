from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import InternationalInfo
from app.utils.catalog import apply_updates, ensure_university, list_response, paginate_query, require_child_write
from app.utils.international_info_utils import serialize_international_info


def create_international_info_service(request: dict, db: Session, user_info: dict | None = None):
    ensure_university(db, request["university_id"])
    require_child_write(db, user_info, request["university_id"])
    item = InternationalInfo(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "International Info created successfully", "international_info": serialize_international_info(item)}


def get_all_international_info_service(db: Session, page: int = 1, limit: int = 10, user_info: dict | None = None, university_id: int | None = None):
    query = db.query(InternationalInfo)
    if university_id is not None:
        query = query.filter(InternationalInfo.university_id == university_id)
    page, limit, total, items = paginate_query(query, page, limit, InternationalInfo.id.desc())
    return list_response("International Info list fetched successfully", page, limit, total, "international_infos", items)


def get_international_info_details_service(international_info_id: int, db: Session, user_info: dict | None = None):
    item = db.query(InternationalInfo).filter(InternationalInfo.id == international_info_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="International Info not found")
    return {"status": True, "message": "International Info details fetched successfully", "international_info": serialize_international_info(item)}


def update_international_info_service(international_info_id: int, request: dict, db: Session, user_info: dict | None = None):
    item = db.query(InternationalInfo).filter(InternationalInfo.id == international_info_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="International Info not found")
    require_child_write(db, user_info, item.university_id)
    apply_updates(item, request)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "International Info updated successfully", "international_info": serialize_international_info(item)}


def delete_international_info_service(international_info_id: int, db: Session, user_info: dict | None = None):
    item = db.query(InternationalInfo).filter(InternationalInfo.id == international_info_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="International Info not found")
    require_child_write(db, user_info, item.university_id)
    db.delete(item)
    db.commit()
    return {"status": True, "message": "International Info deleted successfully"}
