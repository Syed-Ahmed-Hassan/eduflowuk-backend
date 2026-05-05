from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import UniversityMedia
from app.utils.university_media_utils import serialize_university_media


def create_university_media_service(request: dict, db: Session, user_info: dict | None = None):
    item = UniversityMedia(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {
        "status": True,
        "message": "University Media created successfully",
        "university_media": serialize_university_media(item),
    }


def get_all_university_media_service(db: Session, page: int = 1, limit: int = 10, user_info: dict | None = None):
    page = max(page, 1)
    limit = min(max(limit, 1), 100)

    query = db.query(UniversityMedia)
    total = query.count()
    items = query.order_by(UniversityMedia.id.desc()).offset((page - 1) * limit).limit(limit).all()

    return {
        "status": True,
        "message": "University Media list fetched successfully",
        "page": page,
        "limit": limit,
        "total": total,
        "university_medias": [serialize_university_media(item) for item in items],
    }


def get_university_media_details_service(university_media_id: int, db: Session, user_info: dict | None = None):
    item = db.query(UniversityMedia).filter(UniversityMedia.id == university_media_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="University Media not found")

    return {
        "status": True,
        "message": "University Media details fetched successfully",
        "university_media": serialize_university_media(item),
    }


def update_university_media_service(university_media_id: int, request: dict, db: Session, user_info: dict | None = None):
    item = db.query(UniversityMedia).filter(UniversityMedia.id == university_media_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="University Media not found")

    for key, value in request.items():
        if hasattr(item, key):
            setattr(item, key, value)

    db.commit()
    db.refresh(item)

    return {
        "status": True,
        "message": "University Media updated successfully",
        "university_media": serialize_university_media(item),
    }


def delete_university_media_service(university_media_id: int, db: Session, user_info: dict | None = None):
    item = db.query(UniversityMedia).filter(UniversityMedia.id == university_media_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="University Media not found")

    db.delete(item)
    db.commit()

    return {
        "status": True,
        "message": "University Media deleted successfully",
    }
