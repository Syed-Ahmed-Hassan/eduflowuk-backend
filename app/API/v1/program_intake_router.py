from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.platform_schemas import ProgramIntakeCreate, ProgramIntakeUpdate
from app.services.program_intake_services import (
    create_program_intake_service,
    delete_program_intake_service,
    get_all_program_intake_service,
    get_program_intake_details_service,
    update_program_intake_service,
)
from app.utils.current_user import get_current_user

router = APIRouter(prefix="/api/program_intake", tags=["Program Intake"])


@router.post("/create_program_intake")
def create_program_intake(request: ProgramIntakeCreate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return create_program_intake_service(request.model_dump(exclude_none=True), db, user_info)


@router.get("/get_all_program_intake")
def get_all_program_intake(page: int = 1, limit: int = 10, program_id: int | None = None, db: Session = Depends(get_db)):
    return get_all_program_intake_service(db, page, limit, program_id)


@router.get("/get_program_intake_details")
def get_program_intake_details(program_intake_id: int, db: Session = Depends(get_db)):
    return get_program_intake_details_service(program_intake_id, db)


@router.put("/update_program_intake")
def update_program_intake(program_intake_id: int, request: ProgramIntakeUpdate, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return update_program_intake_service(program_intake_id, request.model_dump(exclude_unset=True), db, user_info)


@router.delete("/delete_program_intake")
def delete_program_intake(program_intake_id: int, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return delete_program_intake_service(program_intake_id, db, user_info)
