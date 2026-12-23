from datetime import datetime

from sqlalchemy import Column, Date, DateTime, Enum, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from database import Base


class ProgramIntake(Base):
    __tablename__ = "program_intakes"

    id = Column(Integer, primary_key=True, index=True)
    program_id = Column(Integer, ForeignKey("programs.id", ondelete="CASCADE"), nullable=False, index=True)
    intake = Column(String(7), nullable=False, index=True)
    start_date = Column(Date)
    status = Column(
        Enum("upcoming", "open", "closed", "full", name="program_intake_status_enum", native_enum=False),
        default="upcoming",
        nullable=False,
    )
    application_deadline_home = Column(Date)
    application_deadline_international = Column(Date)
    document_deadline_international = Column(Date)
    deposit_deadline_international = Column(Date)
    deadline_source = Column(
        Enum("standard", "course", name="program_intake_deadline_source_enum", native_enum=False),
        default="standard",
        nullable=False,
    )
    source_url = Column(String(500))
    last_verified_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    program = relationship("Program", back_populates="intakes")
