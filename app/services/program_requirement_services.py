from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import ProgramRequirement
from app.utils.program_requirement_utils import serialize_program_requirement


def create_program_requirement_service(request: dict, db: Session, user_info: dict | None = None):
    item = ProgramRequirement(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {
        "status": True,
        "message": "Program Requirement created successfully",
        "program_requirement": serialize_program_requirement(item),
    }


def get_all_program_requirement_service(db: Session, page: int = 1, limit: int = 10, user_info: dict | None = None):
    page = max(page, 1)
    limit = min(max(limit, 1), 100)

    query = db.query(ProgramRequirement)
    total = query.count()
    items = query.order_by(ProgramRequirement.id.desc()).offset((page - 1) * limit).limit(limit).all()

    return {
        "status": True,
        "message": "Program Requirement list fetched successfully",
        "page": page,
        "limit": limit,
        "total": total,
        "program_requirements": [serialize_program_requirement(item) for item in items],
    }


def get_program_requirement_details_service(program_requirement_id: int, db: Session, user_info: dict | None = None):
    item = db.query(ProgramRequirement).filter(ProgramRequirement.id == program_requirement_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Program Requirement not found")

    return {
        "status": True,
        "message": "Program Requirement details fetched successfully",
        "program_requirement": serialize_program_requirement(item),
    }


def update_program_requirement_service(program_requirement_id: int, request: dict, db: Session, user_info: dict | None = None):
    item = db.query(ProgramRequirement).filter(ProgramRequirement.id == program_requirement_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Program Requirement not found")

    for key, value in request.items():
        if hasattr(item, key):
            setattr(item, key, value)

    db.commit()
    db.refresh(item)

    return {
        "status": True,
        "message": "Program Requirement updated successfully",
        "program_requirement": serialize_program_requirement(item),
    }


def delete_program_requirement_service(program_requirement_id: int, db: Session, user_info: dict | None = None):
    item = db.query(ProgramRequirement).filter(ProgramRequirement.id == program_requirement_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Program Requirement not found")

    db.delete(item)
    db.commit()

    return {
        "status": True,
        "message": "Program Requirement deleted successfully",
    }
