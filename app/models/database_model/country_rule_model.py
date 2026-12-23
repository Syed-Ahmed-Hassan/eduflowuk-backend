from datetime import datetime

from sqlalchemy import JSON, Column, DateTime, Enum, ForeignKey, Integer, Numeric, String, Text

from database import Base


class CountryRule(Base):
    __tablename__ = "country_rules"

    id = Column(Integer, primary_key=True, index=True)
    university_id = Column(Integer, ForeignKey("universities.id", ondelete="CASCADE"), nullable=False, index=True)
    country_code = Column(String(2), index=True)
    region = Column(String(100))
    degree_level = Column(String(50))
    deposit_type = Column(
        Enum("fixed", "percent", "full", name="country_rule_deposit_type_enum", native_enum=False)
    )
    deposit_value = Column(Numeric(10, 2))
    accepted_english_qualifications = Column(JSON)
    grade_equivalences = Column(JSON)
    notes = Column(Text)
    source_url = Column(String(500))
    last_verified_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
