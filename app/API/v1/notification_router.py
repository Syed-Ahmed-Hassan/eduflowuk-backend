from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.platform_schemas import NotificationPreferenceUpdate
from app.services.notification_services import (
    get_my_notifications_service,
    get_preferences_service,
    mark_read_service,
    update_preferences_service,
)
from app.utils.current_user import get_current_user

router = APIRouter(prefix="/api/notification", tags=["Notification"])


@router.get("/get_my_notifications")
def get_my_notifications(unread_only: bool = False, page: int = 1, limit: int = 10, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return get_my_notifications_service(db, user_info, unread_only, page, limit)


@router.put("/mark_read")
def mark_read(notification_id: int, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return mark_read_service(notification_id, db, user_info)


@router.get("/get_preferences")
def get_preferences(db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return get_preferences_service(db, user_info)


@router.put("/update_preferences")
def update_preferences(request: NotificationPreferenceUpdate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return update_preferences_service(request.model_dump(exclude_unset=True), db, user_info)
