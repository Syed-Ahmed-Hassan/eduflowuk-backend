from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.university.schemas import UniversityCreate, UniversityUpdate
from app.services.university_services import (
    create_university_service,
    delete_university_service,
    get_all_university_service,
    get_university_details_service,
    update_university_service,
)
from app.utils.current_user import get_current_user, get_current_user_optional


router = APIRouter(prefix="/api/university", tags=["University Operations"])


@router.post("/create_university")
def create_university(
    request: UniversityCreate,
    db: Session = Depends(get_db),
    user_info: dict = Depends(get_current_user),
):
    return create_university_service(request.model_dump(exclude_none=True), db, user_info)


@router.get("/get_all_university")
def get_all_university(
    page: int = 1,
    limit: int = 10,
    db: Session = Depends(get_db),
    user_info: dict | None = Depends(get_current_user_optional),
):
    return get_all_university_service(db, page, limit, user_info)


@router.get("/get_university_details")
def get_university_details(
    university_id: int,
    db: Session = Depends(get_db),
    user_info: dict | None = Depends(get_current_user_optional),
):
    return get_university_details_service(university_id, db, user_info)


@router.put("/update_university")
def update_university(
    university_id: int,
    request: UniversityUpdate,
    db: Session = Depends(get_db),
    user_info: dict = Depends(get_current_user),
):
    return update_university_service(university_id, request.model_dump(exclude_unset=True), db, user_info)


@router.delete("/delete_university")
def delete_university(
    university_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(get_current_user),
):
    return delete_university_service(university_id, db, user_info)
