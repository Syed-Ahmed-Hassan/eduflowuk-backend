from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.admission.schemas import AdmissionCreate, AdmissionUpdate
from app.services.admission_services import (
    create_admission_service,
    delete_admission_service,
    get_admission_details_service,
    get_all_admission_service,
    update_admission_service,
)
from app.utils.current_user import get_current_user, get_current_user_optional


router = APIRouter(prefix="/api/admission", tags=["Admission Operations"])


@router.post("/create_admission")
def create_admission(request: AdmissionCreate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return create_admission_service(request.model_dump(exclude_none=True), db, user_info)


@router.get("/get_all_admission")
def get_all_admission(page: int = 1, limit: int = 10, university_id: int | None = None, db: Session = Depends(get_db), user_info: dict | None = Depends(get_current_user_optional)):
    return get_all_admission_service(db, page, limit, user_info, university_id)


@router.get("/get_admission_details")
def get_admission_details(admission_id: int, db: Session = Depends(get_db), user_info: dict | None = Depends(get_current_user_optional)):
    return get_admission_details_service(admission_id, db, user_info)


@router.put("/update_admission")
def update_admission(admission_id: int, request: AdmissionUpdate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return update_admission_service(admission_id, request.model_dump(exclude_unset=True), db, user_info)


@router.delete("/delete_admission")
def delete_admission(admission_id: int, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return delete_admission_service(admission_id, db, user_info)
