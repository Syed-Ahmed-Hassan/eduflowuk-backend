from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.program_requirement.schemas import ProgramRequirementCreate, ProgramRequirementUpdate
from app.services.program_requirement_services import (
    create_program_requirement_service,
    delete_program_requirement_service,
    get_program_requirement_details_service,
    get_all_program_requirement_service,
    update_program_requirement_service,
)
from app.utils.current_user import get_current_user


router = APIRouter(prefix="/api/program_requirement", tags=["Program Requirement Operations"])


@router.post("/create_program_requirement")
def create_program_requirement(
    request: ProgramRequirementCreate,
    db: Session = Depends(get_db),
    user_info: dict = Depends(get_current_user),
):
    return create_program_requirement_service(request.model_dump(exclude_none=True), db, user_info)


@router.get("/get_all_program_requirement")
def get_all_program_requirement(
    page: int = 1,
    limit: int = 10,
    db: Session = Depends(get_db),
    user_info: dict = Depends(get_current_user),
):
    return get_all_program_requirement_service(db, page, limit, user_info)


@router.get("/get_program_requirement_details")
def get_program_requirement_details(
    program_requirement_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(get_current_user),
):
    return get_program_requirement_details_service(program_requirement_id, db, user_info)


@router.put("/update_program_requirement")
def update_program_requirement(
    program_requirement_id: int,
    request: ProgramRequirementUpdate,
    db: Session = Depends(get_db),
    user_info: dict = Depends(get_current_user),
):
    return update_program_requirement_service(program_requirement_id, request.model_dump(exclude_unset=True, exclude_none=True), db, user_info)


@router.delete("/delete_program_requirement")
def delete_program_requirement(
    program_requirement_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(get_current_user),
):
    return delete_program_requirement_service(program_requirement_id, db, user_info)
