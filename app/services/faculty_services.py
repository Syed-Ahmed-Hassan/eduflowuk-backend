from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import Faculty
from app.utils.faculty_utils import serialize_faculty


def create_faculty_service(request: dict, db: Session, user_info: dict | None = None):
    item = Faculty(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {
        "status": True,
        "message": "Faculty created successfully",
        "faculty": serialize_faculty(item),
    }


def get_all_faculty_service(db: Session, page: int = 1, limit: int = 10, user_info: dict | None = None):
    page = max(page, 1)
    limit = min(max(limit, 1), 100)

    query = db.query(Faculty)
    total = query.count()
    items = query.order_by(Faculty.id.desc()).offset((page - 1) * limit).limit(limit).all()

    return {
        "status": True,
        "message": "Faculty list fetched successfully",
        "page": page,
        "limit": limit,
        "total": total,
        "facultys": [serialize_faculty(item) for item in items],
    }


def get_faculty_details_service(faculty_id: int, db: Session, user_info: dict | None = None):
    item = db.query(Faculty).filter(Faculty.id == faculty_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Faculty not found")

    return {
        "status": True,
        "message": "Faculty details fetched successfully",
        "faculty": serialize_faculty(item),
    }


def update_faculty_service(faculty_id: int, request: dict, db: Session, user_info: dict | None = None):
    item = db.query(Faculty).filter(Faculty.id == faculty_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Faculty not found")

    for key, value in request.items():
        if hasattr(item, key):
            setattr(item, key, value)

    db.commit()
    db.refresh(item)

    return {
        "status": True,
        "message": "Faculty updated successfully",
        "faculty": serialize_faculty(item),
    }


def delete_faculty_service(faculty_id: int, db: Session, user_info: dict | None = None):
    item = db.query(Faculty).filter(Faculty.id == faculty_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Faculty not found")

    db.delete(item)
    db.commit()

    return {
        "status": True,
        "message": "Faculty deleted successfully",
    }
