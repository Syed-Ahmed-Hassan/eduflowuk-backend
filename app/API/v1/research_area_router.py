from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.research_area.schemas import ResearchAreaCreate, ResearchAreaUpdate
from app.services.research_area_services import (
    create_research_area_service,
    delete_research_area_service,
    get_all_research_area_service,
    get_research_area_details_service,
    update_research_area_service,
)
from app.utils.current_user import get_current_user, get_current_user_optional


router = APIRouter(prefix="/api/research_area", tags=["Research Area Operations"])


@router.post("/create_research_area")
def create_research_area(request: ResearchAreaCreate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return create_research_area_service(request.model_dump(exclude_none=True), db, user_info)


@router.get("/get_all_research_area")
def get_all_research_area(page: int = 1, limit: int = 10, university_id: int | None = None, db: Session = Depends(get_db), user_info: dict | None = Depends(get_current_user_optional)):
    return get_all_research_area_service(db, page, limit, user_info, university_id)


@router.get("/get_research_area_details")
def get_research_area_details(research_area_id: int, db: Session = Depends(get_db), user_info: dict | None = Depends(get_current_user_optional)):
    return get_research_area_details_service(research_area_id, db, user_info)


@router.put("/update_research_area")
def update_research_area(research_area_id: int, request: ResearchAreaUpdate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return update_research_area_service(research_area_id, request.model_dump(exclude_unset=True), db, user_info)


@router.delete("/delete_research_area")
def delete_research_area(research_area_id: int, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return delete_research_area_service(research_area_id, db, user_info)
