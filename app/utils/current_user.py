from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from database import get_db
from app.models.database_model import User
from app.utils.auth_utils import decode_access_token

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> dict:
    if credentials is None or not credentials.credentials:
        raise HTTPException(status_code=401, detail="Authorization token missing")

    payload = decode_access_token(credentials.credentials)
    user = db.query(User).filter(User.uuid == payload.get("sub")).first()
    if user is None:
        raise HTTPException(status_code=401, detail="User not found for token")

    payload["uuid"] = user.uuid
    payload["email"] = user.email
    payload["full_name"] = user.full_name
    payload["role_id"] = user.role_id
    payload["role_name"] = user.role.role_name if user.role else payload.get("role_name")
    payload["is_active"] = user.is_active
    payload["email_verified"] = bool(getattr(user, "email_verified", False))
    return payload


def get_current_user_optional(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> dict | None:
    if credentials is None or not credentials.credentials:
        return None
    return get_current_user(credentials=credentials, db=db)
