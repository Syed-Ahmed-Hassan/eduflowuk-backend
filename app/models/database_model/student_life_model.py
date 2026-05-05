from sqlalchemy import Column, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from database import Base


class StudentLife(Base):
    __tablename__ = "student_life"

    id = Column(Integer, primary_key=True, index=True)
    university_id = Column(
        Integer,
        ForeignKey("universities.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    category = Column(
        Enum("societies", "sports", "events", name="student_life_category_enum", native_enum=False)
    )
    title = Column(String(255))
    description = Column(Text)

    university = relationship("University", back_populates="student_life_items")
