from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.platform_schemas import AdvisorAskRequest
from app.services.advisor_services import ask_advisor_service
from app.utils.current_user import get_current_user

router = APIRouter(prefix="/api/advisor", tags=["Advisor"])


@router.post("/ask_advisor")
def ask_advisor(request: AdvisorAskRequest, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return ask_advisor_service(request.model_dump(), db, user_info)
