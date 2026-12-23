from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.accommodation.schemas import AccommodationCreate, AccommodationUpdate
from app.services.accommodation_services import (
    create_accommodation_service,
    delete_accommodation_service,
    get_accommodation_details_service,
    get_all_accommodation_service,
    update_accommodation_service,
)
from app.utils.current_user import get_current_user, get_current_user_optional


router = APIRouter(prefix="/api/accommodation", tags=["Accommodation Operations"])


@router.post("/create_accommodation")
def create_accommodation(request: AccommodationCreate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return create_accommodation_service(request.model_dump(exclude_none=True), db, user_info)


@router.get("/get_all_accommodation")
def get_all_accommodation(page: int = 1, limit: int = 10, university_id: int | None = None, db: Session = Depends(get_db), user_info: dict | None = Depends(get_current_user_optional)):
    return get_all_accommodation_service(db, page, limit, user_info, university_id)


@router.get("/get_accommodation_details")
def get_accommodation_details(accommodation_id: int, db: Session = Depends(get_db), user_info: dict | None = Depends(get_current_user_optional)):
    return get_accommodation_details_service(accommodation_id, db, user_info)


@router.put("/update_accommodation")
def update_accommodation(accommodation_id: int, request: AccommodationUpdate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return update_accommodation_service(accommodation_id, request.model_dump(exclude_unset=True), db, user_info)


@router.delete("/delete_accommodation")
def delete_accommodation(accommodation_id: int, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return delete_accommodation_service(accommodation_id, db, user_info)
