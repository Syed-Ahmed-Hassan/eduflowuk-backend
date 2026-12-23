from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import FeesFunding
from app.utils.catalog import apply_updates, ensure_university, list_response, paginate_query, require_child_write
from app.utils.fees_funding_utils import serialize_fees_funding


def create_fees_funding_service(request: dict, db: Session, user_info: dict | None = None):
    ensure_university(db, request["university_id"])
    require_child_write(db, user_info, request["university_id"])
    item = FeesFunding(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Fees Funding created successfully", "fees_funding": serialize_fees_funding(item)}


def get_all_fees_funding_service(db: Session, page: int = 1, limit: int = 10, user_info: dict | None = None, university_id: int | None = None):
    query = db.query(FeesFunding)
    if university_id is not None:
        query = query.filter(FeesFunding.university_id == university_id)
    page, limit, total, items = paginate_query(query, page, limit, FeesFunding.id.desc())
    return list_response("Fees Funding list fetched successfully", page, limit, total, "fees_fundings", items)


def get_fees_funding_details_service(fees_funding_id: int, db: Session, user_info: dict | None = None):
    item = db.query(FeesFunding).filter(FeesFunding.id == fees_funding_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Fees Funding not found")
    return {"status": True, "message": "Fees Funding details fetched successfully", "fees_funding": serialize_fees_funding(item)}


def update_fees_funding_service(fees_funding_id: int, request: dict, db: Session, user_info: dict | None = None):
    item = db.query(FeesFunding).filter(FeesFunding.id == fees_funding_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Fees Funding not found")
    require_child_write(db, user_info, item.university_id)
    apply_updates(item, request)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Fees Funding updated successfully", "fees_funding": serialize_fees_funding(item)}


def delete_fees_funding_service(fees_funding_id: int, db: Session, user_info: dict | None = None):
    item = db.query(FeesFunding).filter(FeesFunding.id == fees_funding_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Fees Funding not found")
    require_child_write(db, user_info, item.university_id)
    db.delete(item)
    db.commit()
    return {"status": True, "message": "Fees Funding deleted successfully"}
