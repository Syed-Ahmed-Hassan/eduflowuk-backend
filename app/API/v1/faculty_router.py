from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.faculty.schemas import FacultyCreate, FacultyUpdate
from app.services.faculty_services import (
    create_faculty_service,
    delete_faculty_service,
    get_all_faculty_service,
    get_faculty_details_service,
    update_faculty_service,
)
from app.utils.current_user import get_current_user, get_current_user_optional


router = APIRouter(prefix="/api/faculty", tags=["Faculty Operations"])


@router.post("/create_faculty")
def create_faculty(request: FacultyCreate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return create_faculty_service(request.model_dump(exclude_none=True), db, user_info)


@router.get("/get_all_faculty")
def get_all_faculty(page: int = 1, limit: int = 10, university_id: int | None = None, db: Session = Depends(get_db), user_info: dict | None = Depends(get_current_user_optional)):
    return get_all_faculty_service(db, page, limit, user_info, university_id)


@router.get("/get_faculty_details")
def get_faculty_details(faculty_id: int, db: Session = Depends(get_db), user_info: dict | None = Depends(get_current_user_optional)):
    return get_faculty_details_service(faculty_id, db, user_info)


@router.put("/update_faculty")
def update_faculty(faculty_id: int, request: FacultyUpdate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return update_faculty_service(faculty_id, request.model_dump(exclude_unset=True), db, user_info)


@router.delete("/delete_faculty")
def delete_faculty(faculty_id: int, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return delete_faculty_service(faculty_id, db, user_info)
