from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import Scholarship
from app.utils.scholarship_utils import serialize_scholarship


def create_scholarship_service(request: dict, db: Session, user_info: dict | None = None):
    item = Scholarship(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {
        "status": True,
        "message": "Scholarship created successfully",
        "scholarship": serialize_scholarship(item),
    }


def get_all_scholarship_service(db: Session, page: int = 1, limit: int = 10, user_info: dict | None = None):
    page = max(page, 1)
    limit = min(max(limit, 1), 100)

    query = db.query(Scholarship)
    total = query.count()
    items = query.order_by(Scholarship.id.desc()).offset((page - 1) * limit).limit(limit).all()

    return {
        "status": True,
        "message": "Scholarship list fetched successfully",
        "page": page,
        "limit": limit,
        "total": total,
        "scholarships": [serialize_scholarship(item) for item in items],
    }


def get_scholarship_details_service(scholarship_id: int, db: Session, user_info: dict | None = None):
    item = db.query(Scholarship).filter(Scholarship.id == scholarship_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Scholarship not found")

    return {
        "status": True,
        "message": "Scholarship details fetched successfully",
        "scholarship": serialize_scholarship(item),
    }


def update_scholarship_service(scholarship_id: int, request: dict, db: Session, user_info: dict | None = None):
    item = db.query(Scholarship).filter(Scholarship.id == scholarship_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Scholarship not found")

    for key, value in request.items():
        if hasattr(item, key):
            setattr(item, key, value)

    db.commit()
    db.refresh(item)

    return {
        "status": True,
        "message": "Scholarship updated successfully",
        "scholarship": serialize_scholarship(item),
    }


def delete_scholarship_service(scholarship_id: int, db: Session, user_info: dict | None = None):
    item = db.query(Scholarship).filter(Scholarship.id == scholarship_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Scholarship not found")

    db.delete(item)
    db.commit()

    return {
        "status": True,
        "message": "Scholarship deleted successfully",
    }
