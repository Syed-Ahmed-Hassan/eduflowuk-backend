from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.platform_schemas import EligibilityCheckRequest, EligibilityMatchRequest
from app.services.eligibility_services import check_program_service, match_programs_service
from app.utils.current_user import get_current_user_optional

router = APIRouter(prefix="/api/eligibility", tags=["Eligibility"])


@router.post("/check_program")
def check_program(request: EligibilityCheckRequest, db: Session = Depends(get_db), user_info: dict | None = Depends(get_current_user_optional)):
    return check_program_service(db, request.model_dump(), user_info)


@router.post("/match_programs")
def match_programs(request: EligibilityMatchRequest, db: Session = Depends(get_db), user_info: dict | None = Depends(get_current_user_optional)):
    return match_programs_service(db, request.model_dump(), user_info)
