from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.fees_funding.schemas import FeesFundingCreate, FeesFundingUpdate
from app.services.fees_funding_services import (
    create_fees_funding_service,
    delete_fees_funding_service,
    get_all_fees_funding_service,
    get_fees_funding_details_service,
    update_fees_funding_service,
)
from app.utils.current_user import get_current_user, get_current_user_optional


router = APIRouter(prefix="/api/fees_funding", tags=["Fees Funding Operations"])


@router.post("/create_fees_funding")
def create_fees_funding(request: FeesFundingCreate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return create_fees_funding_service(request.model_dump(exclude_none=True), db, user_info)


@router.get("/get_all_fees_funding")
def get_all_fees_funding(page: int = 1, limit: int = 10, university_id: int | None = None, db: Session = Depends(get_db), user_info: dict | None = Depends(get_current_user_optional)):
    return get_all_fees_funding_service(db, page, limit, user_info, university_id)


@router.get("/get_fees_funding_details")
def get_fees_funding_details(fees_funding_id: int, db: Session = Depends(get_db), user_info: dict | None = Depends(get_current_user_optional)):
    return get_fees_funding_details_service(fees_funding_id, db, user_info)


@router.put("/update_fees_funding")
def update_fees_funding(fees_funding_id: int, request: FeesFundingUpdate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return update_fees_funding_service(fees_funding_id, request.model_dump(exclude_unset=True), db, user_info)


@router.delete("/delete_fees_funding")
def delete_fees_funding(fees_funding_id: int, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return delete_fees_funding_service(fees_funding_id, db, user_info)
