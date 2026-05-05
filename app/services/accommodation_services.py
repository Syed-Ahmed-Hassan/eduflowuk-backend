from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import Accommodation
from app.utils.accommodation_utils import serialize_accommodation


def create_accommodation_service(request: dict, db: Session, user_info: dict | None = None):
    item = Accommodation(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {
        "status": True,
        "message": "Accommodation created successfully",
        "accommodation": serialize_accommodation(item),
    }


def get_all_accommodation_service(db: Session, page: int = 1, limit: int = 10, user_info: dict | None = None):
    page = max(page, 1)
    limit = min(max(limit, 1), 100)

    query = db.query(Accommodation)
    total = query.count()
    items = query.order_by(Accommodation.id.desc()).offset((page - 1) * limit).limit(limit).all()

    return {
        "status": True,
        "message": "Accommodation list fetched successfully",
        "page": page,
        "limit": limit,
        "total": total,
        "accommodations": [serialize_accommodation(item) for item in items],
    }


def get_accommodation_details_service(accommodation_id: int, db: Session, user_info: dict | None = None):
    item = db.query(Accommodation).filter(Accommodation.id == accommodation_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Accommodation not found")

    return {
        "status": True,
        "message": "Accommodation details fetched successfully",
        "accommodation": serialize_accommodation(item),
    }


def update_accommodation_service(accommodation_id: int, request: dict, db: Session, user_info: dict | None = None):
    item = db.query(Accommodation).filter(Accommodation.id == accommodation_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Accommodation not found")

    for key, value in request.items():
        if hasattr(item, key):
            setattr(item, key, value)

    db.commit()
    db.refresh(item)

    return {
        "status": True,
        "message": "Accommodation updated successfully",
        "accommodation": serialize_accommodation(item),
    }


def delete_accommodation_service(accommodation_id: int, db: Session, user_info: dict | None = None):
    item = db.query(Accommodation).filter(Accommodation.id == accommodation_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Accommodation not found")

    db.delete(item)
    db.commit()

    return {
        "status": True,
        "message": "Accommodation deleted successfully",
    }
