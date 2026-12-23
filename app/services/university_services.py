from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import University
from app.utils.permissions import require_platform_admin, require_university_write
from app.utils.university_utils import serialize_university


def create_university_service(request: dict, db: Session, user_info: dict | None = None):
    require_platform_admin(user_info)
    item = University(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {
        "status": True,
        "message": "University created successfully",
        "university": serialize_university(item),
    }


def get_all_university_service(db: Session, page: int = 1, limit: int = 10, user_info: dict | None = None):
    page = max(page, 1)
    limit = min(max(limit, 1), 100)

    query = db.query(University)
    total = query.count()
    items = query.order_by(University.id.desc()).offset((page - 1) * limit).limit(limit).all()

    return {
        "status": True,
        "message": "University list fetched successfully",
        "page": page,
        "limit": limit,
        "total": total,
        "universitys": [serialize_university(item) for item in items],
    }


def get_university_details_service(university_id: int, db: Session, user_info: dict | None = None):
    item = db.query(University).filter(University.id == university_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="University not found")

    return {
        "status": True,
        "message": "University details fetched successfully",
        "university": serialize_university(item),
    }


def update_university_service(university_id: int, request: dict, db: Session, user_info: dict | None = None):
    require_university_write(db, user_info, university_id)
    item = db.query(University).filter(University.id == university_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="University not found")

    for key, value in request.items():
        if hasattr(item, key):
            setattr(item, key, value)

    db.commit()
    db.refresh(item)

    return {
        "status": True,
        "message": "University updated successfully",
        "university": serialize_university(item),
    }


def delete_university_service(university_id: int, db: Session, user_info: dict | None = None):
    require_platform_admin(user_info)
    item = db.query(University).filter(University.id == university_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="University not found")

    db.delete(item)
    db.commit()

    return {
        "status": True,
        "message": "University deleted successfully",
    }
