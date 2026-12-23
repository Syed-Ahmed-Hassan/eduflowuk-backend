from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import ResearchArea
from app.utils.catalog import apply_updates, ensure_university, list_response, paginate_query, require_child_write
from app.utils.research_area_utils import serialize_research_area


def create_research_area_service(request: dict, db: Session, user_info: dict | None = None):
    ensure_university(db, request["university_id"])
    require_child_write(db, user_info, request["university_id"])
    item = ResearchArea(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Research Area created successfully", "research_area": serialize_research_area(item)}


def get_all_research_area_service(db: Session, page: int = 1, limit: int = 10, user_info: dict | None = None, university_id: int | None = None):
    query = db.query(ResearchArea)
    if university_id is not None:
        query = query.filter(ResearchArea.university_id == university_id)
    page, limit, total, items = paginate_query(query, page, limit, ResearchArea.id.desc())
    return list_response("Research Area list fetched successfully", page, limit, total, "research_areas", items)


def get_research_area_details_service(research_area_id: int, db: Session, user_info: dict | None = None):
    item = db.query(ResearchArea).filter(ResearchArea.id == research_area_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Research Area not found")
    return {"status": True, "message": "Research Area details fetched successfully", "research_area": serialize_research_area(item)}


def update_research_area_service(research_area_id: int, request: dict, db: Session, user_info: dict | None = None):
    item = db.query(ResearchArea).filter(ResearchArea.id == research_area_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Research Area not found")
    require_child_write(db, user_info, item.university_id)
    apply_updates(item, request)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Research Area updated successfully", "research_area": serialize_research_area(item)}


def delete_research_area_service(research_area_id: int, db: Session, user_info: dict | None = None):
    item = db.query(ResearchArea).filter(ResearchArea.id == research_area_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Research Area not found")
    require_child_write(db, user_info, item.university_id)
    db.delete(item)
    db.commit()
    return {"status": True, "message": "Research Area deleted successfully"}
