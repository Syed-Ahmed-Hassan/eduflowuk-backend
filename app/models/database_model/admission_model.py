from sqlalchemy import Column, ForeignKey, Integer, Numeric, Text
from sqlalchemy.orm import relationship

from database import Base


class Admission(Base):
    __tablename__ = "admissions"

    id = Column(Integer, primary_key=True, index=True)
    university_id = Column(
        Integer,
        ForeignKey("universities.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    application_process = Column(Text)
    entry_requirements = Column(Text)
    visa_requirements = Column(Text)
    application_fee = Column(Numeric(10, 2))

    university = relationship("University", back_populates="admissions_entries")
