from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text, UniqueConstraint

from database import Base


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_uuid = Column(String(36), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    kind = Column(String(50), default="deadline", nullable=False)
    related_id = Column(Integer)
    is_read = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class NotificationPreference(Base):
    __tablename__ = "notification_preferences"
    __table_args__ = (UniqueConstraint("user_uuid", name="uq_notification_preferences_user"),)

    id = Column(Integer, primary_key=True, index=True)
    user_uuid = Column(String(36), nullable=False, index=True)
    deadline_email = Column(Boolean, default=True, nullable=False)
    marketing_email = Column(Boolean, default=False, nullable=False)
