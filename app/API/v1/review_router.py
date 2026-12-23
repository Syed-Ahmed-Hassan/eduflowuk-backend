from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.review.schemas import ReviewCreate, ReviewModerate, ReviewUpdate
from app.services.review_services import (
    create_review_service,
    delete_review_service,
    get_all_review_service,
    get_review_details_service,
    moderate_review_service,
    update_review_service,
)
from app.utils.current_user import get_current_user, get_current_user_optional


router = APIRouter(prefix="/api/review", tags=["Review Operations"])


@router.post("/create_review")
def create_review(
    request: ReviewCreate,
    db: Session = Depends(get_db),
    user_info: dict = Depends(get_current_user),
):
    return create_review_service(request.model_dump(exclude_none=True), db, user_info)


@router.get("/get_all_review")
def get_all_review(
    page: int = 1,
    limit: int = 10,
    university_id: int | None = None,
    db: Session = Depends(get_db),
    user_info: dict | None = Depends(get_current_user_optional),
):
    return get_all_review_service(db, page, limit, user_info, university_id)


@router.get("/get_review_details")
def get_review_details(
    review_id: int,
    db: Session = Depends(get_db),
    user_info: dict | None = Depends(get_current_user_optional),
):
    return get_review_details_service(review_id, db, user_info)


@router.put("/update_review")
def update_review(
    review_id: int,
    request: ReviewUpdate,
    db: Session = Depends(get_db),
    user_info: dict = Depends(get_current_user),
):
    return update_review_service(review_id, request.model_dump(exclude_unset=True), db, user_info)


@router.delete("/delete_review")
def delete_review(
    review_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(get_current_user),
):
    return delete_review_service(review_id, db, user_info)


@router.put("/moderate_review")
def moderate_review(
    review_id: int,
    request: ReviewModerate,
    db: Session = Depends(get_db),
    user_info: dict = Depends(get_current_user),
):
    return moderate_review_service(review_id, request.status, db, user_info)
