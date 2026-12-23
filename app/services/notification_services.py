from datetime import date, timedelta

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import Application, Notification, NotificationPreference, ProgramIntake, Shortlist, StudentProfile
from app.utils.crud_helpers import serialize_model
from app.utils.permissions import require_authenticated

REMINDER_DAYS = (30, 14, 7, 1)


def _preferences(db: Session, user_uuid: str) -> NotificationPreference:
    item = db.query(NotificationPreference).filter(NotificationPreference.user_uuid == user_uuid).first()
    if item is None:
        item = NotificationPreference(user_uuid=user_uuid, deadline_email=True, marketing_email=False)
        db.add(item)
        db.commit()
        db.refresh(item)
    return item


def _generate_deadline_reminders(db: Session, user_uuid: str) -> None:
    profile = db.query(StudentProfile).filter(StudentProfile.user_uuid == user_uuid).first()
    fee_status = profile.fee_status if profile else "unsure"
    program_ids = {row.program_id for row in db.query(Shortlist).filter(Shortlist.user_uuid == user_uuid).all()}
    program_ids.update(row.program_id for row in db.query(Application).filter(Application.user_uuid == user_uuid).all())
    if not program_ids:
        return
    intakes = db.query(ProgramIntake).filter(ProgramIntake.program_id.in_(program_ids)).all()
    today = date.today()
    for intake in intakes:
        deadline = intake.application_deadline_home if fee_status == "home" else intake.application_deadline_international
        if not deadline:
            continue
        days = (deadline - today).days
        if days in REMINDER_DAYS:
            exists = (
                db.query(Notification)
                .filter(
                    Notification.user_uuid == user_uuid,
                    Notification.kind == "deadline",
                    Notification.related_id == intake.id,
                    Notification.title == f"Deadline in {days} days",
                )
                .first()
            )
            if exists is None:
                db.add(
                    Notification(
                        user_uuid=user_uuid,
                        title=f"Deadline in {days} days",
                        message=f"An application deadline is on {deadline.isoformat()}.",
                        kind="deadline",
                        related_id=intake.id,
                    )
                )
    db.commit()


def get_my_notifications_service(db: Session, user_info: dict, unread_only: bool = False, page: int = 1, limit: int = 10):
    require_authenticated(user_info)
    _generate_deadline_reminders(db, user_info["uuid"])
    page = max(page, 1)
    limit = min(max(limit, 1), 100)
    query = db.query(Notification).filter(Notification.user_uuid == user_info["uuid"])
    if unread_only:
        query = query.filter(Notification.is_read.is_(False))
    total = query.count()
    items = query.order_by(Notification.id.desc()).offset((page - 1) * limit).limit(limit).all()
    return {
        "status": True,
        "message": "Notifications fetched successfully",
        "page": page,
        "limit": limit,
        "total": total,
        "notifications": [serialize_model(item) for item in items],
    }


def mark_read_service(notification_id: int, db: Session, user_info: dict):
    require_authenticated(user_info)
    item = db.query(Notification).filter(Notification.id == notification_id, Notification.user_uuid == user_info["uuid"]).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Notification not found")
    item.is_read = True
    db.commit()
    return {"status": True, "message": "Notification marked as read"}


def get_preferences_service(db: Session, user_info: dict):
    require_authenticated(user_info)
    item = _preferences(db, user_info["uuid"])
    return {"status": True, "message": "Notification preferences fetched successfully", "notification_preferences": serialize_model(item)}


def update_preferences_service(payload: dict, db: Session, user_info: dict):
    require_authenticated(user_info)
    item = _preferences(db, user_info["uuid"])
    if "deadline_email" in payload and payload["deadline_email"] is not None:
        item.deadline_email = payload["deadline_email"]
    if "marketing_email" in payload and payload["marketing_email"] is not None:
        item.marketing_email = payload["marketing_email"]
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Notification preferences saved", "notification_preferences": serialize_model(item)}
