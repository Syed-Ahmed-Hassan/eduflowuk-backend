from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.international_info.schemas import InternationalInfoCreate, InternationalInfoUpdate
from app.services.international_info_services import (
    create_international_info_service,
    delete_international_info_service,
    get_all_international_info_service,
    get_international_info_details_service,
    update_international_info_service,
)
from app.utils.current_user import get_current_user, get_current_user_optional


router = APIRouter(prefix="/api/international_info", tags=["International Info Operations"])


@router.post("/create_international_info")
def create_international_info(request: InternationalInfoCreate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return create_international_info_service(request.model_dump(exclude_none=True), db, user_info)


@router.get("/get_all_international_info")
def get_all_international_info(page: int = 1, limit: int = 10, university_id: int | None = None, db: Session = Depends(get_db), user_info: dict | None = Depends(get_current_user_optional)):
    return get_all_international_info_service(db, page, limit, user_info, university_id)


@router.get("/get_international_info_details")
def get_international_info_details(international_info_id: int, db: Session = Depends(get_db), user_info: dict | None = Depends(get_current_user_optional)):
    return get_international_info_details_service(international_info_id, db, user_info)


@router.put("/update_international_info")
def update_international_info(international_info_id: int, request: InternationalInfoUpdate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return update_international_info_service(international_info_id, request.model_dump(exclude_unset=True), db, user_info)


@router.delete("/delete_international_info")
def delete_international_info(international_info_id: int, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return delete_international_info_service(international_info_id, db, user_info)
