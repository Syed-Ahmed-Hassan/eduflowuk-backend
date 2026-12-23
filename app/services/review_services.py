from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import Review
from app.utils.catalog import apply_updates, ensure_university, list_response, paginate_query
from app.utils.permissions import is_platform_admin, require_platform_admin, require_student, require_verified_email
from app.utils.review_utils import serialize_review


def create_review_service(request: dict, db: Session, user_info: dict | None = None):
    require_student(user_info)
    require_verified_email(user_info)
    ensure_university(db, request["university_id"])
    payload = dict(request)
    payload["author_uuid"] = user_info["uuid"]
    payload["status"] = "pending"
    payload["is_verified_student"] = True
    item = Review(**payload)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Review created successfully", "review": serialize_review(item)}


def get_all_review_service(
    db: Session,
    page: int = 1,
    limit: int = 10,
    user_info: dict | None = None,
    university_id: int | None = None,
):
    query = db.query(Review)
    if university_id is not None:
        query = query.filter(Review.university_id == university_id)
    if not is_platform_admin(user_info):
        query = query.filter(Review.status == "approved")
    page, limit, total, items = paginate_query(query, page, limit, Review.id.desc())
    return list_response("Review list fetched successfully", page, limit, total, "reviews", items)


def get_review_details_service(review_id: int, db: Session, user_info: dict | None = None):
    item = db.query(Review).filter(Review.id == review_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Review not found")
    if item.status != "approved" and not is_platform_admin(user_info) and (not user_info or item.author_uuid != user_info.get("uuid")):
        raise HTTPException(status_code=404, detail="Review not found")
    return {"status": True, "message": "Review details fetched successfully", "review": serialize_review(item)}


def update_review_service(review_id: int, request: dict, db: Session, user_info: dict | None = None):
    item = db.query(Review).filter(Review.id == review_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Review not found")
    if not user_info or item.author_uuid != user_info.get("uuid"):
        raise HTTPException(status_code=403, detail="You can only edit your own review")
    request.pop("author_uuid", None)
    request.pop("status", None)
    apply_updates(item, request)
    item.status = "pending"
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Review updated successfully", "review": serialize_review(item)}


def delete_review_service(review_id: int, db: Session, user_info: dict | None = None):
    item = db.query(Review).filter(Review.id == review_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Review not found")
    is_author = user_info and item.author_uuid == user_info.get("uuid")
    if not (is_author or is_platform_admin(user_info)):
        raise HTTPException(status_code=403, detail="You can only delete your own review")
    db.delete(item)
    db.commit()
    return {"status": True, "message": "Review deleted successfully"}


def moderate_review_service(review_id: int, status: str, db: Session, user_info: dict):
    require_platform_admin(user_info)
    if status not in {"pending", "approved", "rejected"}:
        raise HTTPException(status_code=422, detail="status must be pending, approved or rejected")
    item = db.query(Review).filter(Review.id == review_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Review not found")
    item.status = status
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Review moderated successfully", "review": serialize_review(item)}
