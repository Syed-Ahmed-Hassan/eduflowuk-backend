from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import StudentLife
from app.utils.student_life_utils import serialize_student_life


def create_student_life_service(request: dict, db: Session, user_info: dict | None = None):
    item = StudentLife(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {
        "status": True,
        "message": "Student Life created successfully",
        "student_life": serialize_student_life(item),
    }


def get_all_student_life_service(db: Session, page: int = 1, limit: int = 10, user_info: dict | None = None):
    page = max(page, 1)
    limit = min(max(limit, 1), 100)

    query = db.query(StudentLife)
    total = query.count()
    items = query.order_by(StudentLife.id.desc()).offset((page - 1) * limit).limit(limit).all()

    return {
        "status": True,
        "message": "Student Life list fetched successfully",
        "page": page,
        "limit": limit,
        "total": total,
        "student_lifes": [serialize_student_life(item) for item in items],
    }


def get_student_life_details_service(student_life_id: int, db: Session, user_info: dict | None = None):
    item = db.query(StudentLife).filter(StudentLife.id == student_life_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Student Life not found")

    return {
        "status": True,
        "message": "Student Life details fetched successfully",
        "student_life": serialize_student_life(item),
    }


def update_student_life_service(student_life_id: int, request: dict, db: Session, user_info: dict | None = None):
    item = db.query(StudentLife).filter(StudentLife.id == student_life_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Student Life not found")

    for key, value in request.items():
        if hasattr(item, key):
            setattr(item, key, value)

    db.commit()
    db.refresh(item)

    return {
        "status": True,
        "message": "Student Life updated successfully",
        "student_life": serialize_student_life(item),
    }


def delete_student_life_service(student_life_id: int, db: Session, user_info: dict | None = None):
    item = db.query(StudentLife).filter(StudentLife.id == student_life_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Student Life not found")

    db.delete(item)
    db.commit()

    return {
        "status": True,
        "message": "Student Life deleted successfully",
    }
