from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import Admission
from app.utils.admission_utils import serialize_admission


def create_admission_service(request: dict, db: Session, user_info: dict | None = None):
    item = Admission(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {
        "status": True,
        "message": "Admission created successfully",
        "admission": serialize_admission(item),
    }


def get_all_admission_service(db: Session, page: int = 1, limit: int = 10, user_info: dict | None = None):
    page = max(page, 1)
    limit = min(max(limit, 1), 100)

    query = db.query(Admission)
    total = query.count()
    items = query.order_by(Admission.id.desc()).offset((page - 1) * limit).limit(limit).all()

    return {
        "status": True,
        "message": "Admission list fetched successfully",
        "page": page,
        "limit": limit,
        "total": total,
        "admissions": [serialize_admission(item) for item in items],
    }


def get_admission_details_service(admission_id: int, db: Session, user_info: dict | None = None):
    item = db.query(Admission).filter(Admission.id == admission_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Admission not found")

    return {
        "status": True,
        "message": "Admission details fetched successfully",
        "admission": serialize_admission(item),
    }


def update_admission_service(admission_id: int, request: dict, db: Session, user_info: dict | None = None):
    item = db.query(Admission).filter(Admission.id == admission_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Admission not found")

    for key, value in request.items():
        if hasattr(item, key):
            setattr(item, key, value)

    db.commit()
    db.refresh(item)

    return {
        "status": True,
        "message": "Admission updated successfully",
        "admission": serialize_admission(item),
    }


def delete_admission_service(admission_id: int, db: Session, user_info: dict | None = None):
    item = db.query(Admission).filter(Admission.id == admission_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Admission not found")

    db.delete(item)
    db.commit()

    return {
        "status": True,
        "message": "Admission deleted successfully",
    }
