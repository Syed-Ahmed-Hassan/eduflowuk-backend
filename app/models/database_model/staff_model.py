from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, UniqueConstraint

from database import Base


class UniversityStaff(Base):
    __tablename__ = "university_staff"
    __table_args__ = (UniqueConstraint("university_id", "user_uuid", name="uq_university_staff"),)

    id = Column(Integer, primary_key=True, index=True)
    university_id = Column(Integer, ForeignKey("universities.id", ondelete="CASCADE"), nullable=False, index=True)
    user_uuid = Column(String(36), ForeignKey("user.uuid", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
