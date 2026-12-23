from fastapi import APIRouter, Depends, Request
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.platform_schemas import DocumentConfirmRequest, DocumentUploadRequest
from app.services.document_services import (
    confirm_upload_service,
    create_upload_url_service,
    delete_document_service,
    download_file_service,
    get_download_url_service,
    get_my_documents_service,
    upload_file_service,
)
from app.utils.current_user import get_current_user

router = APIRouter(prefix="/api/document", tags=["Document"])


@router.post("/create_upload_url")
def create_upload_url(request: DocumentUploadRequest, http_request: Request, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return create_upload_url_service(request.model_dump(), db, user_info, str(http_request.base_url).rstrip("/"))


@router.put("/upload_file")
async def upload_file(document_id: int, expires_at: int, token: str, request: Request, db: Session = Depends(get_db)):
    content = await request.body()
    return upload_file_service(document_id, expires_at, token, content, db)


@router.post("/confirm_upload")
def confirm_upload(request: DocumentConfirmRequest, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return confirm_upload_service(request.document_id, db, user_info)


@router.get("/get_my_documents")
def get_my_documents(db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return get_my_documents_service(db, user_info)


@router.get("/get_download_url")
def get_download_url(document_id: int, http_request: Request, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return get_download_url_service(document_id, db, user_info, str(http_request.base_url).rstrip("/"))


@router.get("/download_file")
def download_file(document_id: int, expires_at: int, token: str, db: Session = Depends(get_db)):
    item, path = download_file_service(document_id, expires_at, token, db)
    return FileResponse(path, media_type=item.content_type, filename=item.file_name)


@router.delete("/delete_document")
def delete_document(document_id: int, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return delete_document_service(document_id, db, user_info)
