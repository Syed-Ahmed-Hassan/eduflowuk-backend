from sqlalchemy import Column, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from database import Base


class ResearchArea(Base):
    __tablename__ = "research_areas"

    id = Column(Integer, primary_key=True, index=True)
    university_id = Column(
        Integer,
        ForeignKey("universities.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    title = Column(String(255))
    description = Column(Text)

    university = relationship("University", back_populates="research_areas")
