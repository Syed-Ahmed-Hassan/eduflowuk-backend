from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.scholarship.schemas import ScholarshipCreate, ScholarshipUpdate
from app.services.scholarship_services import (
    create_scholarship_service,
    delete_scholarship_service,
    get_all_scholarship_service,
    get_scholarship_details_service,
    update_scholarship_service,
)
from app.utils.current_user import get_current_user, get_current_user_optional


router = APIRouter(prefix="/api/scholarship", tags=["Scholarship Operations"])


@router.post("/create_scholarship")
def create_scholarship(request: ScholarshipCreate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return create_scholarship_service(request.model_dump(exclude_none=True), db, user_info)


@router.get("/get_all_scholarship")
def get_all_scholarship(page: int = 1, limit: int = 10, university_id: int | None = None, db: Session = Depends(get_db), user_info: dict | None = Depends(get_current_user_optional)):
    return get_all_scholarship_service(db, page, limit, user_info, university_id)


@router.get("/get_scholarship_details")
def get_scholarship_details(scholarship_id: int, db: Session = Depends(get_db), user_info: dict | None = Depends(get_current_user_optional)):
    return get_scholarship_details_service(scholarship_id, db, user_info)


@router.put("/update_scholarship")
def update_scholarship(scholarship_id: int, request: ScholarshipUpdate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return update_scholarship_service(scholarship_id, request.model_dump(exclude_unset=True), db, user_info)


@router.delete("/delete_scholarship")
def delete_scholarship(scholarship_id: int, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return delete_scholarship_service(scholarship_id, db, user_info)
