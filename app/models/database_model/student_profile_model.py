from datetime import datetime

from sqlalchemy import JSON, Boolean, Column, DateTime, Integer, Numeric, String

from database import Base


class StudentProfile(Base):
    __tablename__ = "student_profile"

    id = Column(Integer, primary_key=True, index=True)
    user_uuid = Column(String(36), unique=True, nullable=False, index=True)
    nationality = Column(String(2))
    country_of_residence = Column(String(2))
    region = Column(String(100))
    fee_status = Column(String(20), default="unsure", nullable=False)
    needs_visa = Column(Boolean)
    target_level = Column(String(50))
    target_intake = Column(String(7))
    subject_interests = Column(JSON)
    budget_total = Column(Numeric(12, 2))
    budget_currency = Column(String(3), default="GBP")
    qualifications = Column(JSON)
    english_tests = Column(JSON)
    study_gap_months = Column(Integer)
    previous_visa_refusal = Column(Boolean)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
