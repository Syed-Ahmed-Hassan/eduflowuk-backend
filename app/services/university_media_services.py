from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import UniversityMedia
from app.utils.catalog import apply_updates, ensure_university, list_response, paginate_query, require_child_write
from app.utils.university_media_utils import serialize_university_media


def create_university_media_service(request: dict, db: Session, user_info: dict | None = None):
    ensure_university(db, request["university_id"])
    require_child_write(db, user_info, request["university_id"])
    item = UniversityMedia(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "University Media created successfully", "university_media": serialize_university_media(item)}


def get_all_university_media_service(db: Session, page: int = 1, limit: int = 10, user_info: dict | None = None, university_id: int | None = None):
    query = db.query(UniversityMedia)
    if university_id is not None:
        query = query.filter(UniversityMedia.university_id == university_id)
    page, limit, total, items = paginate_query(query, page, limit, UniversityMedia.id.desc())
    return list_response("University Media list fetched successfully", page, limit, total, "university_medias", items)


def get_university_media_details_service(university_media_id: int, db: Session, user_info: dict | None = None):
    item = db.query(UniversityMedia).filter(UniversityMedia.id == university_media_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="University Media not found")
    return {"status": True, "message": "University Media details fetched successfully", "university_media": serialize_university_media(item)}


def update_university_media_service(university_media_id: int, request: dict, db: Session, user_info: dict | None = None):
    item = db.query(UniversityMedia).filter(UniversityMedia.id == university_media_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="University Media not found")
    require_child_write(db, user_info, item.university_id)
    if "university_id" in request:
        ensure_university(db, request["university_id"])
        require_child_write(db, user_info, request["university_id"])
    apply_updates(item, request)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "University Media updated successfully", "university_media": serialize_university_media(item)}


def delete_university_media_service(university_media_id: int, db: Session, user_info: dict | None = None):
    item = db.query(UniversityMedia).filter(UniversityMedia.id == university_media_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="University Media not found")
    require_child_write(db, user_info, item.university_id)
    db.delete(item)
    db.commit()
    return {"status": True, "message": "University Media deleted successfully"}
