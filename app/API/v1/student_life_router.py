from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.student_life.schemas import StudentLifeCreate, StudentLifeUpdate
from app.services.student_life_services import (
    create_student_life_service,
    delete_student_life_service,
    get_all_student_life_service,
    get_student_life_details_service,
    update_student_life_service,
)
from app.utils.current_user import get_current_user, get_current_user_optional


router = APIRouter(prefix="/api/student_life", tags=["Student Life Operations"])


@router.post("/create_student_life")
def create_student_life(request: StudentLifeCreate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return create_student_life_service(request.model_dump(exclude_none=True), db, user_info)


@router.get("/get_all_student_life")
def get_all_student_life(page: int = 1, limit: int = 10, university_id: int | None = None, db: Session = Depends(get_db), user_info: dict | None = Depends(get_current_user_optional)):
    return get_all_student_life_service(db, page, limit, user_info, university_id)


@router.get("/get_student_life_details")
def get_student_life_details(student_life_id: int, db: Session = Depends(get_db), user_info: dict | None = Depends(get_current_user_optional)):
    return get_student_life_details_service(student_life_id, db, user_info)


@router.put("/update_student_life")
def update_student_life(student_life_id: int, request: StudentLifeUpdate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return update_student_life_service(student_life_id, request.model_dump(exclude_unset=True), db, user_info)


@router.delete("/delete_student_life")
def delete_student_life(student_life_id: int, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return delete_student_life_service(student_life_id, db, user_info)
