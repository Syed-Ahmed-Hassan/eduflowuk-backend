from sqlalchemy import Boolean, Column, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from database import Base


class UniversityMedia(Base):
    __tablename__ = "university_media"

    id = Column(Integer, primary_key=True, index=True)
    university_id = Column(
        Integer,
        ForeignKey("universities.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    media_type = Column(
        Enum("image", "video", name="university_media_type_enum", native_enum=False)
    )
    url = Column(Text, nullable=False)
    title = Column(String(255))
    is_featured = Column(Boolean, default=False, nullable=False)

    university = relationship("University", back_populates="media_items")
