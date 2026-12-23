from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.platform_schemas import EnquiryCreate, EnquiryReply, EnquiryStatusUpdate
from app.services.enquiry_services import (
    create_enquiry_service,
    get_my_enquiries_service,
    get_university_enquiries_service,
    reply_enquiry_service,
    update_enquiry_status_service,
)
from app.utils.current_user import get_current_user

router = APIRouter(prefix="/api/enquiry", tags=["Enquiry"])


@router.post("/create_enquiry")
def create_enquiry(request: EnquiryCreate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return create_enquiry_service(request.model_dump(), db, user_info)


@router.get("/get_my_enquiries")
def get_my_enquiries(page: int = 1, limit: int = 10, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return get_my_enquiries_service(db, user_info, page, limit)


@router.get("/get_university_enquiries")
def get_university_enquiries(university_id: int, status: str | None = None, page: int = 1, limit: int = 10, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return get_university_enquiries_service(db, user_info, university_id, status, page, limit)


@router.post("/reply_enquiry")
def reply_enquiry(enquiry_id: int, request: EnquiryReply, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return reply_enquiry_service(enquiry_id, request.message, db, user_info)


@router.put("/update_enquiry_status")
def update_enquiry_status(enquiry_id: int, request: EnquiryStatusUpdate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return update_enquiry_status_service(enquiry_id, request.status, db, user_info)
