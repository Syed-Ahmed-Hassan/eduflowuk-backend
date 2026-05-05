from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import Review
from app.utils.review_utils import serialize_review


def create_review_service(request: dict, db: Session, user_info: dict | None = None):
    item = Review(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {
        "status": True,
        "message": "Review created successfully",
        "review": serialize_review(item),
    }


def get_all_review_service(db: Session, page: int = 1, limit: int = 10, user_info: dict | None = None):
    page = max(page, 1)
    limit = min(max(limit, 1), 100)

    query = db.query(Review)
    total = query.count()
    items = query.order_by(Review.id.desc()).offset((page - 1) * limit).limit(limit).all()

    return {
        "status": True,
        "message": "Review list fetched successfully",
        "page": page,
        "limit": limit,
        "total": total,
        "reviews": [serialize_review(item) for item in items],
    }


def get_review_details_service(review_id: int, db: Session, user_info: dict | None = None):
    item = db.query(Review).filter(Review.id == review_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Review not found")

    return {
        "status": True,
        "message": "Review details fetched successfully",
        "review": serialize_review(item),
    }


def update_review_service(review_id: int, request: dict, db: Session, user_info: dict | None = None):
    item = db.query(Review).filter(Review.id == review_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Review not found")

    for key, value in request.items():
        if hasattr(item, key):
            setattr(item, key, value)

    db.commit()
    db.refresh(item)

    return {
        "status": True,
        "message": "Review updated successfully",
        "review": serialize_review(item),
    }


def delete_review_service(review_id: int, db: Session, user_info: dict | None = None):
    item = db.query(Review).filter(Review.id == review_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Review not found")

    db.delete(item)
    db.commit()

    return {
        "status": True,
        "message": "Review deleted successfully",
    }
