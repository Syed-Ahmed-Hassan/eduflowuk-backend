from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import InternationalInfo
from app.utils.international_info_utils import serialize_international_info


def create_international_info_service(request: dict, db: Session, user_info: dict | None = None):
    item = InternationalInfo(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {
        "status": True,
        "message": "International Info created successfully",
        "international_info": serialize_international_info(item),
    }


def get_all_international_info_service(db: Session, page: int = 1, limit: int = 10, user_info: dict | None = None):
    page = max(page, 1)
    limit = min(max(limit, 1), 100)

    query = db.query(InternationalInfo)
    total = query.count()
    items = query.order_by(InternationalInfo.id.desc()).offset((page - 1) * limit).limit(limit).all()

    return {
        "status": True,
        "message": "International Info list fetched successfully",
        "page": page,
        "limit": limit,
        "total": total,
        "international_infos": [serialize_international_info(item) for item in items],
    }


def get_international_info_details_service(international_info_id: int, db: Session, user_info: dict | None = None):
    item = db.query(InternationalInfo).filter(InternationalInfo.id == international_info_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="International Info not found")

    return {
        "status": True,
        "message": "International Info details fetched successfully",
        "international_info": serialize_international_info(item),
    }


def update_international_info_service(international_info_id: int, request: dict, db: Session, user_info: dict | None = None):
    item = db.query(InternationalInfo).filter(InternationalInfo.id == international_info_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="International Info not found")

    for key, value in request.items():
        if hasattr(item, key):
            setattr(item, key, value)

    db.commit()
    db.refresh(item)

    return {
        "status": True,
        "message": "International Info updated successfully",
        "international_info": serialize_international_info(item),
    }


def delete_international_info_service(international_info_id: int, db: Session, user_info: dict | None = None):
    item = db.query(InternationalInfo).filter(InternationalInfo.id == international_info_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="International Info not found")

    db.delete(item)
    db.commit()

    return {
        "status": True,
        "message": "International Info deleted successfully",
    }
