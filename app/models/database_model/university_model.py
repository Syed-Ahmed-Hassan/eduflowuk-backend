from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Enum, Integer, Numeric, String, Text
from sqlalchemy.orm import relationship

from database import Base


class University(Base):
    __tablename__ = "universities"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    slug = Column(String(255), unique=True, index=True)
    logo_url = Column(Text)
    banner_url = Column(Text)
    description = Column(Text)
    short_description = Column(Text)
    tagline = Column(String(255))
    website_url = Column(String(255))

    country = Column(String(100))
    city = Column(String(100))
    address = Column(Text)
    latitude = Column(Numeric(10, 7))
    longitude = Column(Numeric(10, 7))

    established_year = Column(Integer)
    university_type = Column(
        Enum("public", "private", name="university_type_enum", native_enum=False)
    )
    ranking_global = Column(Integer)
    ranking_uk = Column(Integer)

    total_students = Column(Integer)
    international_students = Column(Integer)

    email = Column(String(255))
    phone = Column(String(50))

    created_by = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )
    is_verified = Column(Boolean, default=False, nullable=False)

    media_items = relationship(
        "UniversityMedia", back_populates="university", cascade="all, delete-orphan"
    )
    faculties = relationship(
        "Faculty", back_populates="university", cascade="all, delete-orphan"
    )
    programs = relationship(
        "Program", back_populates="university", cascade="all, delete-orphan"
    )
    scholarships = relationship(
        "Scholarship", back_populates="university", cascade="all, delete-orphan"
    )
    accommodations = relationship(
        "Accommodation", back_populates="university", cascade="all, delete-orphan"
    )
    student_life_items = relationship(
        "StudentLife", back_populates="university", cascade="all, delete-orphan"
    )
    research_areas = relationship(
        "ResearchArea", back_populates="university", cascade="all, delete-orphan"
    )
    admissions_entries = relationship(
        "Admission", back_populates="university", cascade="all, delete-orphan"
    )
    international_info_entries = relationship(
        "InternationalInfo", back_populates="university", cascade="all, delete-orphan"
    )
    fees_funding_entries = relationship(
        "FeesFunding", back_populates="university", cascade="all, delete-orphan"
    )
    contacts = relationship(
        "Contact", back_populates="university", cascade="all, delete-orphan"
    )
    reviews = relationship(
        "Review", back_populates="university", cascade="all, delete-orphan"
    )
