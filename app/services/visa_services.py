from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import Application, StudentProfile, VisaItem
from app.utils.crud_helpers import serialize_model
from app.utils.permissions import require_student


def get_visa_checklist_service(application_id: int, db: Session, user_info: dict):
    require_student(user_info)
    application = db.query(Application).filter(Application.id == application_id, Application.user_uuid == user_info["uuid"]).first()
    if application is None:
        raise HTTPException(status_code=404, detail="Application not found")
    profile = db.query(StudentProfile).filter(StudentProfile.user_uuid == user_info["uuid"]).first()
    if not profile or not profile.needs_visa:
        return {"status": True, "message": "Visa checklist is not required", "visa_items": []}
    items = db.query(VisaItem).filter(VisaItem.application_id == application_id).all()
    return {"status": True, "message": "Visa checklist fetched successfully", "visa_items": [serialize_model(item) for item in items]}


def update_visa_item_service(visa_item_id: int, is_done: bool, db: Session, user_info: dict):
    require_student(user_info)
    item = db.query(VisaItem).filter(VisaItem.id == visa_item_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Visa item not found")
    application = db.query(Application).filter(Application.id == item.application_id, Application.user_uuid == user_info["uuid"]).first()
    if application is None:
        raise HTTPException(status_code=404, detail="Visa item not found")
    item.is_done = is_done
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Visa item updated successfully", "visa_item": serialize_model(item)}
