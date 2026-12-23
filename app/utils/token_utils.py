import hashlib
import secrets
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.models.database_model import AuthToken


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def create_auth_token(
    db: Session,
    purpose: str,
    user_uuid: str | None = None,
    email: str | None = None,
    university_id: int | None = None,
    hours: int = 24,
) -> str:
    raw = secrets.token_urlsafe(32)
    record = AuthToken(
        user_uuid=user_uuid,
        email=email,
        university_id=university_id,
        purpose=purpose,
        token_hash=hash_token(raw),
        expires_at=datetime.utcnow() + timedelta(hours=hours),
    )
    db.add(record)
    db.commit()
    return raw


def consume_auth_token(db: Session, raw_token: str, purpose: str) -> AuthToken | None:
    record = (
        db.query(AuthToken)
        .filter(
            AuthToken.token_hash == hash_token(raw_token),
            AuthToken.purpose == purpose,
            AuthToken.used_at.is_(None),
        )
        .first()
    )
    if record is None:
        return None
    if record.expires_at < datetime.utcnow():
        return None
    record.used_at = datetime.utcnow()
    db.commit()
    db.refresh(record)
    return record
