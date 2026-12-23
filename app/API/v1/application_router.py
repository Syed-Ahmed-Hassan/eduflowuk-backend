from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.platform_schemas import ApplicationCreate, ApplicationTaskUpdate, ApplicationUpdate
from app.services.application_services import (
    create_application_service,
    delete_application_service,
    get_application_details_service,
    get_my_applications_service,
    update_application_service,
    update_task_service,
)
from app.utils.current_user import get_current_user

router = APIRouter(prefix="/api/application", tags=["Application"])


@router.post("/create_application")
def create_application(request: ApplicationCreate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return create_application_service(request.model_dump(), db, user_info)


@router.get("/get_my_applications")
def get_my_applications(db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return get_my_applications_service(db, user_info)


@router.get("/get_application_details")
def get_application_details(application_id: int, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return get_application_details_service(application_id, db, user_info)


@router.put("/update_application")
def update_application(application_id: int, request: ApplicationUpdate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return update_application_service(application_id, request.model_dump(exclude_unset=True), db, user_info)


@router.put("/update_task")
def update_task(application_task_id: int, request: ApplicationTaskUpdate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return update_task_service(application_task_id, request.is_done, db, user_info)


@router.delete("/delete_application")
def delete_application(application_id: int, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return delete_application_service(application_id, db, user_info)
