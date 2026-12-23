from datetime import datetime

from sqlalchemy import Boolean, CheckConstraint, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from database import Base


class Review(Base):
    __tablename__ = "reviews"
    __table_args__ = (CheckConstraint("rating BETWEEN 1 AND 5", name="ck_reviews_rating_range"),)

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, index=True)
    university_id = Column(
        Integer,
        ForeignKey("universities.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    rating = Column(Integer)
    review_text = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    author_uuid = Column(String(36), index=True)
    status = Column(String(20), default="pending", nullable=False)
    is_verified_student = Column(Boolean, default=False, nullable=False)

    university = relationship("University", back_populates="reviews")
