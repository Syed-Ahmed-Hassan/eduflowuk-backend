from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.contact.schemas import ContactCreate, ContactUpdate
from app.services.contact_services import (
    create_contact_service,
    delete_contact_service,
    get_all_contact_service,
    get_contact_details_service,
    update_contact_service,
)
from app.utils.current_user import get_current_user, get_current_user_optional


router = APIRouter(prefix="/api/contact", tags=["Contact Operations"])


@router.post("/create_contact")
def create_contact(request: ContactCreate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return create_contact_service(request.model_dump(exclude_none=True), db, user_info)


@router.get("/get_all_contact")
def get_all_contact(page: int = 1, limit: int = 10, university_id: int | None = None, db: Session = Depends(get_db), user_info: dict | None = Depends(get_current_user_optional)):
    return get_all_contact_service(db, page, limit, user_info, university_id)


@router.get("/get_contact_details")
def get_contact_details(contact_id: int, db: Session = Depends(get_db), user_info: dict | None = Depends(get_current_user_optional)):
    return get_contact_details_service(contact_id, db, user_info)


@router.put("/update_contact")
def update_contact(contact_id: int, request: ContactUpdate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return update_contact_service(contact_id, request.model_dump(exclude_unset=True), db, user_info)


@router.delete("/delete_contact")
def delete_contact(contact_id: int, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return delete_contact_service(contact_id, db, user_info)
