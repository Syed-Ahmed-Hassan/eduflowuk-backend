from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import ResearchArea
from app.utils.research_area_utils import serialize_research_area


def create_research_area_service(request: dict, db: Session, user_info: dict | None = None):
    item = ResearchArea(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {
        "status": True,
        "message": "Research Area created successfully",
        "research_area": serialize_research_area(item),
    }


def get_all_research_area_service(db: Session, page: int = 1, limit: int = 10, user_info: dict | None = None):
    page = max(page, 1)
    limit = min(max(limit, 1), 100)

    query = db.query(ResearchArea)
    total = query.count()
    items = query.order_by(ResearchArea.id.desc()).offset((page - 1) * limit).limit(limit).all()

    return {
        "status": True,
        "message": "Research Area list fetched successfully",
        "page": page,
        "limit": limit,
        "total": total,
        "research_areas": [serialize_research_area(item) for item in items],
    }


def get_research_area_details_service(research_area_id: int, db: Session, user_info: dict | None = None):
    item = db.query(ResearchArea).filter(ResearchArea.id == research_area_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Research Area not found")

    return {
        "status": True,
        "message": "Research Area details fetched successfully",
        "research_area": serialize_research_area(item),
    }


def update_research_area_service(research_area_id: int, request: dict, db: Session, user_info: dict | None = None):
    item = db.query(ResearchArea).filter(ResearchArea.id == research_area_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Research Area not found")

    for key, value in request.items():
        if hasattr(item, key):
            setattr(item, key, value)

    db.commit()
    db.refresh(item)

    return {
        "status": True,
        "message": "Research Area updated successfully",
        "research_area": serialize_research_area(item),
    }


def delete_research_area_service(research_area_id: int, db: Session, user_info: dict | None = None):
    item = db.query(ResearchArea).filter(ResearchArea.id == research_area_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Research Area not found")

    db.delete(item)
    db.commit()

    return {
        "status": True,
        "message": "Research Area deleted successfully",
    }
