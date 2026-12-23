from sqlalchemy import JSON, Boolean, Column, DateTime, ForeignKey, Integer, Numeric, String, Text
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
    min_ielts_component = Column(Numeric(3, 1))
    min_degree_class = Column(String(100))
    min_ucas_points = Column(Integer)
    accepted_qualifications = Column(JSON)
    required_subjects = Column(JSON)
    atas_required = Column(Boolean, default=False, nullable=False)
    interview_required = Column(Boolean, default=False, nullable=False)
    notes = Column(Text)
    last_verified_at = Column(DateTime)
    source_url = Column(String(500))

    program = relationship("Program", back_populates="requirements")
