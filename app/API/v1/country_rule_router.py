from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.platform_schemas import CountryRuleCreate, CountryRuleUpdate
from app.services.country_rule_services import (
    create_country_rule_service,
    delete_country_rule_service,
    get_all_country_rule_service,
    get_country_rule_details_service,
    update_country_rule_service,
)
from app.utils.current_user import get_current_user

router = APIRouter(prefix="/api/country_rule", tags=["Country Rule"])


@router.post("/create_country_rule")
def create_country_rule(request: CountryRuleCreate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return create_country_rule_service(request.model_dump(exclude_none=True), db, user_info)


@router.get("/get_all_country_rule")
def get_all_country_rule(page: int = 1, limit: int = 10, university_id: int | None = None, country_code: str | None = None, db: Session = Depends(get_db)):
    return get_all_country_rule_service(db, page, limit, university_id, country_code)


@router.get("/get_country_rule_details")
def get_country_rule_details(country_rule_id: int, db: Session = Depends(get_db)):
    return get_country_rule_details_service(country_rule_id, db)


@router.put("/update_country_rule")
def update_country_rule(country_rule_id: int, request: CountryRuleUpdate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return update_country_rule_service(country_rule_id, request.model_dump(exclude_unset=True), db, user_info)


@router.delete("/delete_country_rule")
def delete_country_rule(country_rule_id: int, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return delete_country_rule_service(country_rule_id, db, user_info)
