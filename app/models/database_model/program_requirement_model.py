from sqlalchemy import JSON, Boolean, Column, ForeignKey, Integer, Numeric
from sqlalchemy.orm import relationship

from database import Base


class ProgramRequirement(Base):
    __tablename__ = "program_requirements"

    id = Column(Integer, primary_key=True, index=True)
    program_id = Column(
        Integer,
        ForeignKey("programs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    min_ielts = Column(Numeric(3, 1))
    min_toefl = Column(Integer)
    min_gpa = Column(Numeric(3, 2))

    required_documents = Column(JSON)
    english_language_required = Column(Boolean, default=True, nullable=False)

    program = relationship("Program", back_populates="requirements")
