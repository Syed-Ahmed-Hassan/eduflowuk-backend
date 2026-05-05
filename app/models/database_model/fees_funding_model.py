from sqlalchemy import Column, ForeignKey, Integer, Numeric, Text
from sqlalchemy.orm import relationship

from database import Base


class FeesFunding(Base):
    __tablename__ = "fees_funding"

    id = Column(Integer, primary_key=True, index=True)
    university_id = Column(
        Integer,
        ForeignKey("universities.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    avg_tuition_min = Column(Numeric(10, 2))
    avg_tuition_max = Column(Numeric(10, 2))
    living_cost_estimate = Column(Numeric(10, 2))

    loan_options = Column(Text)
    funding_options = Column(Text)

    university = relationship("University", back_populates="fees_funding_entries")
