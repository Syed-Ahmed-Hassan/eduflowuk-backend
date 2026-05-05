from sqlalchemy import JSON, Column, ForeignKey, Integer, Text
from sqlalchemy.orm import relationship

from database import Base


class InternationalInfo(Base):
    __tablename__ = "international_info"

    id = Column(Integer, primary_key=True, index=True)
    university_id = Column(
        Integer,
        ForeignKey("universities.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    support_services = Column(Text)
    visa_guidance = Column(Text)
    english_requirements = Column(Text)
    country_specific_info = Column(JSON)

    university = relationship("University", back_populates="international_info_entries")
