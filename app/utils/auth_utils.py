import base64
import hashlib
import hmac
import json
import os
from datetime import UTC, datetime, timedelta
from typing import Any

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import User, UserRole
from app.settings import settings

DEFAULT_ROLES = [
    {"id": 1, "role_name": "university_admin", "description": "University admin"},
    {"id": 2, "role_name": "student", "description": "Student user"},
    {"id": 3, "role_name": "platform_admin", "description": "Platform admin"},
]


def _normalized_role_name(role_name: str) -> str:
    return role_name.strip().lower().replace(" ", "_")


def ensure_default_roles(db: Session) -> None:
    existing_roles = db.query(UserRole).all()
    existing_ids = {role.id for role in existing_roles}
    existing_names = {_normalized_role_name(role.role_name) for role in existing_roles}

    aliases = {
        "university_admin": {"university_admin"},
        "student": {"student"},
        "platform_admin": {"platform_admin"},
    }

    for role_seed in DEFAULT_ROLES:
        names = aliases[role_seed["role_name"]]
        if existing_names.intersection(names):
            continue
        payload = {
            "role_name": role_seed["role_name"],
            "description": role_seed["description"],
        }
        if role_seed["id"] not in existing_ids:
            payload["id"] = role_seed["id"]
        db.add(UserRole(**payload))
        existing_ids.add(role_seed["id"])
        existing_names.add(role_seed["role_name"])
    db.commit()


def normalize_role_name(role_name: str) -> str:
    normalized = role_name.strip().lower()
    if normalized not in {"student", "university_admin"}:
        raise HTTPException(status_code=400, detail="user_role must be 'student' or 'university_admin'")
    return normalized


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    pwd_hash = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return f"{salt.hex()}:{pwd_hash.hex()}"


def verify_password(plain_password: str, stored_password_hash: str) -> bool:
    try:
        salt_hex, hash_hex = stored_password_hash.split(":", 1)
    except ValueError:
        return False
    salt = bytes.fromhex(salt_hex)
    expected = bytes.fromhex(hash_hex)
    candidate = hashlib.pbkdf2_hmac("sha256", plain_password.encode("utf-8"), salt, 100_000)
    return hmac.compare_digest(candidate, expected)


def _token_secret() -> str:
    if not settings.secret_key:
        raise HTTPException(status_code=500, detail="SECRET_KEY is not configured")
    return settings.secret_key


def _urlsafe_b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("utf-8")


def _urlsafe_unb64(value: str) -> bytes:
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode((value + padding).encode("utf-8"))


def create_access_token(user: User, role_name: str) -> str:
    now = datetime.now(UTC)
    expiry_minutes = settings.access_token_expire_minutes or 60
    _ = role_name
    payload = {
        "sub": user.uuid,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=expiry_minutes)).timestamp()),
    }
    header = {"alg": settings.algorithm or "HS256", "typ": "JWT"}
    if header["alg"] != "HS256":
        raise HTTPException(status_code=500, detail="Only HS256 is supported")

    header_part = _urlsafe_b64(json.dumps(header, separators=(",", ":")).encode("utf-8"))
    payload_part = _urlsafe_b64(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{header_part}.{payload_part}".encode("utf-8")
    signature = hmac.new(_token_secret().encode("utf-8"), signing_input, hashlib.sha256).digest()
    sig_part = _urlsafe_b64(signature)
    return f"{header_part}.{payload_part}.{sig_part}"


def decode_access_token(token: str) -> dict[str, Any]:
    try:
        header_part, payload_part, sig_part = token.split(".")
    except ValueError as exc:
        raise HTTPException(status_code=401, detail="Invalid token format") from exc

    try:
        header = json.loads(_urlsafe_unb64(header_part).decode("utf-8"))
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Invalid token header") from exc

    if header.get("typ") != "JWT" or header.get("alg") != "HS256":
        raise HTTPException(status_code=401, detail="Unsupported token type or algorithm")

    signing_input = f"{header_part}.{payload_part}".encode("utf-8")
    expected_sig = hmac.new(_token_secret().encode("utf-8"), signing_input, hashlib.sha256).digest()
    incoming_sig = _urlsafe_unb64(sig_part)
    if not hmac.compare_digest(incoming_sig, expected_sig):
        raise HTTPException(status_code=401, detail="Invalid token signature")

    try:
        payload = json.loads(_urlsafe_unb64(payload_part).decode("utf-8"))
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Invalid token payload") from exc

    now_ts = int(datetime.now(UTC).timestamp())
    if int(payload.get("exp", 0)) < now_ts:
        raise HTTPException(status_code=401, detail="Token expired")

    return payload


def serialize_user(user: User) -> dict[str, Any]:
    return {
        "uuid": user.uuid,
        "full_name": user.full_name,
        "email": user.email,
        "role_id": user.role_id,
        "role_name": user.role.role_name if user.role else "",
        "is_active": user.is_active,
        "email_verified": bool(getattr(user, "email_verified", False)),
        "created_at": user.created_at,
    }
