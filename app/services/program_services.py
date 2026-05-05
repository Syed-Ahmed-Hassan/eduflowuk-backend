from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import Program
from app.utils.program_utils import serialize_program


def create_program_service(request: dict, db: Session, user_info: dict | None = None):
    item = Program(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {
        "status": True,
        "message": "Program created successfully",
        "program": serialize_program(item),
    }


def get_all_program_service(db: Session, page: int = 1, limit: int = 10, user_info: dict | None = None):
    page = max(page, 1)
    limit = min(max(limit, 1), 100)

    query = db.query(Program)
    total = query.count()
    items = query.order_by(Program.id.desc()).offset((page - 1) * limit).limit(limit).all()

    return {
        "status": True,
        "message": "Program list fetched successfully",
        "page": page,
        "limit": limit,
        "total": total,
        "programs": [serialize_program(item) for item in items],
    }


def get_program_details_service(program_id: int, db: Session, user_info: dict | None = None):
    item = db.query(Program).filter(Program.id == program_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Program not found")

    return {
        "status": True,
        "message": "Program details fetched successfully",
        "program": serialize_program(item),
    }


def update_program_service(program_id: int, request: dict, db: Session, user_info: dict | None = None):
    item = db.query(Program).filter(Program.id == program_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Program not found")

    for key, value in request.items():
        if hasattr(item, key):
            setattr(item, key, value)

    db.commit()
    db.refresh(item)

    return {
        "status": True,
        "message": "Program updated successfully",
        "program": serialize_program(item),
    }


def delete_program_service(program_id: int, db: Session, user_info: dict | None = None):
    item = db.query(Program).filter(Program.id == program_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Program not found")

    db.delete(item)
    db.commit()

    return {
        "status": True,
        "message": "Program deleted successfully",
    }
