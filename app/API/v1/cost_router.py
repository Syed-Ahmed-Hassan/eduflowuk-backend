from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.platform_schemas import CostEstimateRequest, RateCreate
from app.services.cost_services import create_rate_service, estimate_cost_service, get_all_rate_service
from app.utils.current_user import get_current_user

cost_router = APIRouter(prefix="/api/cost", tags=["Cost"])
rate_router = APIRouter(prefix="/api/rate", tags=["Rate"])


@cost_router.post("/estimate_cost")
def estimate_cost(request: CostEstimateRequest, db: Session = Depends(get_db)):
    return estimate_cost_service(db, request.model_dump())


@rate_router.get("/get_all_rate")
def get_all_rate(db: Session = Depends(get_db)):
    return get_all_rate_service(db)


@rate_router.post("/create_rate")
def create_rate(request: RateCreate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return create_rate_service(request.model_dump(), db, user_info)
