import hashlib
import hmac
import os
import time
from pathlib import Path

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import StudentDocument
from app.settings import settings
from app.utils.crud_helpers import serialize_model
from app.utils.permissions import require_student, require_verified_email

ALLOWED_TYPES = {"application/pdf", "image/jpeg", "image/png"}


def storage_root() -> Path:
    root = Path(settings.document_storage_dir or "storage/documents")
    root.mkdir(parents=True, exist_ok=True)
    return root


def _sign(document_id: int, user_uuid: str, action: str, expires_at: int) -> str:
    secret = settings.secret_key or "dev-secret"
    payload = f"{document_id}:{user_uuid}:{action}:{expires_at}"
    return hmac.new(secret.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()


def create_upload_url_service(payload: dict, db: Session, user_info: dict, base_url: str):
    require_student(user_info)
    require_verified_email(user_info)
    if payload["content_type"] not in ALLOWED_TYPES:
        raise HTTPException(status_code=422, detail="Only PDF, JPG and PNG files are accepted")
    storage_key = f"{user_info['uuid']}_{int(time.time())}_{payload['file_name']}"
    item = StudentDocument(
        user_uuid=user_info["uuid"],
        document_type=payload["document_type"],
        file_name=payload["file_name"],
        content_type=payload["content_type"],
        size_bytes=payload["size_bytes"],
        storage_key=storage_key,
        status="pending",
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    expires_at = int(time.time()) + 900
    token = _sign(item.id, user_info["uuid"], "upload", expires_at)
    return {
        "status": True,
        "message": "Upload URL created",
        "document_id": item.id,
        "upload_url": f"{base_url}/api/document/upload_file?document_id={item.id}&expires_at={expires_at}&token={token}",
        "expires_in": 900,
    }


def upload_file_service(document_id: int, expires_at: int, token: str, content: bytes, db: Session):
    item = db.query(StudentDocument).filter(StudentDocument.id == document_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Document not found")
    if expires_at < int(time.time()) or token != _sign(item.id, item.user_uuid, "upload", expires_at):
        raise HTTPException(status_code=403, detail="Upload link is invalid or expired")
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=422, detail="File is larger than 10 MB")
    path = storage_root() / item.storage_key
    path.write_bytes(content)
    item.size_bytes = len(content)
    db.commit()
    return {"status": True, "message": "File uploaded"}


def confirm_upload_service(document_id: int, db: Session, user_info: dict):
    require_student(user_info)
    item = db.query(StudentDocument).filter(StudentDocument.id == document_id, StudentDocument.user_uuid == user_info["uuid"]).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Document not found")
    path = storage_root() / item.storage_key
    if not path.exists():
        raise HTTPException(status_code=422, detail="File has not been uploaded yet")
    item.status = "ready"
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Upload confirmed", "document": serialize_model(item)}


def get_my_documents_service(db: Session, user_info: dict):
    require_student(user_info)
    items = db.query(StudentDocument).filter(StudentDocument.user_uuid == user_info["uuid"]).order_by(StudentDocument.id.desc()).all()
    return {"status": True, "message": "Documents fetched successfully", "documents": [serialize_model(item) for item in items]}


def get_download_url_service(document_id: int, db: Session, user_info: dict, base_url: str):
    require_student(user_info)
    item = db.query(StudentDocument).filter(StudentDocument.id == document_id, StudentDocument.user_uuid == user_info["uuid"]).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Document not found")
    expires_at = int(time.time()) + 300
    token = _sign(item.id, user_info["uuid"], "download", expires_at)
    return {
        "status": True,
        "message": "Download URL created",
        "download_url": f"{base_url}/api/document/download_file?document_id={item.id}&expires_at={expires_at}&token={token}",
        "expires_in": 300,
    }


def download_file_service(document_id: int, expires_at: int, token: str, db: Session):
    item = db.query(StudentDocument).filter(StudentDocument.id == document_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Document not found")
    if expires_at < int(time.time()) or token != _sign(item.id, item.user_uuid, "download", expires_at):
        raise HTTPException(status_code=403, detail="Download link is invalid or expired")
    path = storage_root() / item.storage_key
    if not path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    return item, path


def delete_document_service(document_id: int, db: Session, user_info: dict):
    require_student(user_info)
    item = db.query(StudentDocument).filter(StudentDocument.id == document_id, StudentDocument.user_uuid == user_info["uuid"]).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Document not found")
    path = storage_root() / item.storage_key
    if path.exists():
        os.remove(path)
    db.delete(item)
    db.commit()
    return {"status": True, "message": "Document deleted successfully"}


def delete_user_files(user_uuid: str, db: Session) -> None:
    items = db.query(StudentDocument).filter(StudentDocument.user_uuid == user_uuid).all()
    for item in items:
        path = storage_root() / item.storage_key
        if path.exists():
            os.remove(path)
        db.delete(item)
