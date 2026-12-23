from datetime import datetime

from sqlalchemy import Column, Date, DateTime, Enum, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import relationship

from database import Base


class Program(Base):
    __tablename__ = "programs"

    id = Column(Integer, primary_key=True, index=True)
    university_id = Column(
        Integer,
        ForeignKey("universities.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    faculty_id = Column(Integer, ForeignKey("faculties.id", ondelete="SET NULL"), index=True)

    title = Column(String(255), nullable=False)
    degree_level = Column(
        Enum(
            "foundation",
            "bachelor",
            "integrated-master",
            "pgcert",
            "pgdip",
            "master",
            "phd",
            name="program_degree_level_enum",
            native_enum=False,
        )
    )
    subject_area = Column(String(100))
    campus = Column(
        Enum("singleton-park", "bay", name="program_campus_enum", native_enum=False)
    )
    application_route = Column(
        Enum("ucas", "direct", "partner", name="program_application_route_enum", native_enum=False)
    )
    ucas_code = Column(String(20))
    course_url = Column(String(500))
    fee_year = Column(String(20))
    last_verified_at = Column(DateTime)
    mode = Column(
        Enum("full-time", "part-time", name="program_mode_enum", native_enum=False)
    )
    duration_months = Column(Integer)
    intake = Column(String(50))

    description = Column(Text)
    career_outcomes = Column(Text)

    tuition_fee_home = Column(Numeric(10, 2))
    tuition_fee_international = Column(Numeric(10, 2))

    application_deadline = Column(Date)
    start_date = Column(Date)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    university = relationship("University", back_populates="programs")
    faculty = relationship("Faculty", back_populates="programs")
    requirements = relationship(
        "ProgramRequirement", back_populates="program", cascade="all, delete-orphan"
    )
    intakes = relationship(
        "ProgramIntake", back_populates="program", cascade="all, delete-orphan"
    )
