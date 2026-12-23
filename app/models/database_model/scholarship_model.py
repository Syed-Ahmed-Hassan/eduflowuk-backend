from sqlalchemy import JSON, Column, Date, DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import relationship

from database import Base


class Scholarship(Base):
    __tablename__ = "scholarships"

    id = Column(Integer, primary_key=True, index=True)
    university_id = Column(
        Integer,
        ForeignKey("universities.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    name = Column(String(255), nullable=False)
    description = Column(Text)
    amount = Column(Numeric(10, 2))
    eligibility_criteria = Column(Text)
    deadline = Column(Date)
    amount_type = Column(String(20))
    eligible_fee_status = Column(String(20))
    eligible_countries = Column(JSON)
    degree_levels = Column(JSON)
    opens_at = Column(DateTime)
    application_url = Column(String(500))

    university = relationship("University", back_populates="scholarships")
