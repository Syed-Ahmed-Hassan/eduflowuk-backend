from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String

from database import Base


class AuthToken(Base):
    __tablename__ = "auth_token"

    id = Column(Integer, primary_key=True, index=True)
    user_uuid = Column(String(36), index=True)
    email = Column(String(255), index=True)
    university_id = Column(Integer, index=True)
    purpose = Column(String(50), nullable=False, index=True)
    token_hash = Column(String(64), nullable=False, unique=True, index=True)
    expires_at = Column(DateTime, nullable=False)
    used_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
