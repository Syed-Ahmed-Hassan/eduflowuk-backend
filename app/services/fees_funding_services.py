from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import FeesFunding
from app.utils.fees_funding_utils import serialize_fees_funding


def create_fees_funding_service(request: dict, db: Session, user_info: dict | None = None):
    item = FeesFunding(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {
        "status": True,
        "message": "Fees Funding created successfully",
        "fees_funding": serialize_fees_funding(item),
    }


def get_all_fees_funding_service(db: Session, page: int = 1, limit: int = 10, user_info: dict | None = None):
    page = max(page, 1)
    limit = min(max(limit, 1), 100)

    query = db.query(FeesFunding)
    total = query.count()
    items = query.order_by(FeesFunding.id.desc()).offset((page - 1) * limit).limit(limit).all()

    return {
        "status": True,
        "message": "Fees Funding list fetched successfully",
        "page": page,
        "limit": limit,
        "total": total,
        "fees_fundings": [serialize_fees_funding(item) for item in items],
    }


def get_fees_funding_details_service(fees_funding_id: int, db: Session, user_info: dict | None = None):
    item = db.query(FeesFunding).filter(FeesFunding.id == fees_funding_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Fees Funding not found")

    return {
        "status": True,
        "message": "Fees Funding details fetched successfully",
        "fees_funding": serialize_fees_funding(item),
    }


def update_fees_funding_service(fees_funding_id: int, request: dict, db: Session, user_info: dict | None = None):
    item = db.query(FeesFunding).filter(FeesFunding.id == fees_funding_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Fees Funding not found")

    for key, value in request.items():
        if hasattr(item, key):
            setattr(item, key, value)

    db.commit()
    db.refresh(item)

    return {
        "status": True,
        "message": "Fees Funding updated successfully",
        "fees_funding": serialize_fees_funding(item),
    }


def delete_fees_funding_service(fees_funding_id: int, db: Session, user_info: dict | None = None):
    item = db.query(FeesFunding).filter(FeesFunding.id == fees_funding_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Fees Funding not found")

    db.delete(item)
    db.commit()

    return {
        "status": True,
        "message": "Fees Funding deleted successfully",
    }
