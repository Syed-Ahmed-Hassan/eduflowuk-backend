from datetime import datetime

from sqlalchemy import Column, Date, DateTime, Integer, Numeric, String

from database import Base


class Rate(Base):
    __tablename__ = "rates"

    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(100), nullable=False, index=True)
    value = Column(Numeric(12, 4), nullable=False)
    unit = Column(String(50), nullable=False)
    effective_from = Column(Date, nullable=False)
    source_url = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
