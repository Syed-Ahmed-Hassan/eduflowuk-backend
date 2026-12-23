from sqlalchemy import JSON, Boolean, Column, Enum, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import relationship

from database import Base


class Accommodation(Base):
    __tablename__ = "accommodations"

    id = Column(Integer, primary_key=True, index=True)
    university_id = Column(
        Integer,
        ForeignKey("universities.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    name = Column(String(255))
    type = Column(
        Enum("on-campus", "off-campus", name="accommodation_type_enum", native_enum=False)
    )
    room_type = Column(
        Enum("shared", "en-suite", "studio", name="accommodation_room_type_enum", native_enum=False)
    )

    price_min = Column(Numeric(10, 2))
    price_max = Column(Numeric(10, 2))

    facilities = Column(JSON)
    is_available = Column(Boolean, default=True, nullable=False)
    campus = Column(String(50))
    price_period = Column(String(20))
    contract_weeks = Column(Integer)

    university = relationship("University", back_populates="accommodations")
