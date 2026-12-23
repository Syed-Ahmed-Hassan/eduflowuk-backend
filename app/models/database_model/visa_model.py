from sqlalchemy import Boolean, Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from database import Base


class VisaItem(Base):
    __tablename__ = "visa_items"

    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("applications.id", ondelete="CASCADE"), nullable=False, index=True)
    key = Column(String(50), nullable=False)
    title = Column(String(255), nullable=False)
    source_url = Column(String(500))
    is_done = Column(Boolean, default=False, nullable=False)

    application = relationship("Application", back_populates="visa_items")
