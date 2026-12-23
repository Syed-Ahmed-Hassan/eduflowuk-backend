from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String

from database import Base


class AnalyticsEvent(Base):
    __tablename__ = "analytics_events"

    id = Column(Integer, primary_key=True, index=True)
    event_type = Column(String(50), nullable=False, index=True)
    university_id = Column(Integer, index=True)
    program_id = Column(Integer, index=True)
    user_uuid = Column(String(36), index=True)
    country_code = Column(String(2))
    criterion_key = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
