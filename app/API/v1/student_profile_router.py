from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.platform_schemas import StudentProfileUpdate
from app.services.student_profile_services import get_my_profile_service, update_my_profile_service
from app.utils.current_user import get_current_user

router = APIRouter(prefix="/api/student_profile", tags=["Student Profile"])


@router.get("/get_my_profile")
def get_my_profile(db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return get_my_profile_service(db, user_info)


@router.put("/update_my_profile")
def update_my_profile(request: StudentProfileUpdate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return update_my_profile_service(request.model_dump(exclude_unset=True, mode="json"), db, user_info)
