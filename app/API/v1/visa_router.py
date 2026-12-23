from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.platform_schemas import VisaItemUpdate
from app.services.visa_services import get_visa_checklist_service, update_visa_item_service
from app.utils.current_user import get_current_user

router = APIRouter(prefix="/api/visa", tags=["Visa"])


@router.get("/get_visa_checklist")
def get_visa_checklist(application_id: int, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return get_visa_checklist_service(application_id, db, user_info)


@router.put("/update_visa_item")
def update_visa_item(visa_item_id: int, request: VisaItemUpdate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return update_visa_item_service(visa_item_id, request.is_done, db, user_info)
