from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.university_media.schemas import UniversityMediaCreate, UniversityMediaUpdate
from app.services.university_media_services import (
    create_university_media_service,
    delete_university_media_service,
    get_all_university_media_service,
    get_university_media_details_service,
    update_university_media_service,
)
from app.utils.current_user import get_current_user, get_current_user_optional


router = APIRouter(prefix="/api/university_media", tags=["University Media Operations"])


@router.post("/create_university_media")
def create_university_media(request: UniversityMediaCreate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return create_university_media_service(request.model_dump(exclude_none=True), db, user_info)


@router.get("/get_all_university_media")
def get_all_university_media(page: int = 1, limit: int = 10, university_id: int | None = None, db: Session = Depends(get_db), user_info: dict | None = Depends(get_current_user_optional)):
    return get_all_university_media_service(db, page, limit, user_info, university_id)


@router.get("/get_university_media_details")
def get_university_media_details(university_media_id: int, db: Session = Depends(get_db), user_info: dict | None = Depends(get_current_user_optional)):
    return get_university_media_details_service(university_media_id, db, user_info)


@router.put("/update_university_media")
def update_university_media(university_media_id: int, request: UniversityMediaUpdate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return update_university_media_service(university_media_id, request.model_dump(exclude_unset=True), db, user_info)


@router.delete("/delete_university_media")
def delete_university_media(university_media_id: int, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return delete_university_media_service(university_media_id, db, user_info)
