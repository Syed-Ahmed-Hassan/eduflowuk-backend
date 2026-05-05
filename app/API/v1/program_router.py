from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.program.schemas import ProgramCreate, ProgramUpdate
from app.services.program_services import (
    create_program_service,
    delete_program_service,
    get_program_details_service,
    get_all_program_service,
    update_program_service,
)
from app.utils.current_user import get_current_user


router = APIRouter(prefix="/api/program", tags=["Program Operations"])


@router.post("/create_program")
def create_program(
    request: ProgramCreate,
    db: Session = Depends(get_db),
    user_info: dict = Depends(get_current_user),
):
    return create_program_service(request.model_dump(exclude_none=True), db, user_info)


@router.get("/get_all_program")
def get_all_program(
    page: int = 1,
    limit: int = 10,
    db: Session = Depends(get_db),
    user_info: dict = Depends(get_current_user),
):
    return get_all_program_service(db, page, limit, user_info)


@router.get("/get_program_details")
def get_program_details(
    program_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(get_current_user),
):
    return get_program_details_service(program_id, db, user_info)


@router.put("/update_program")
def update_program(
    program_id: int,
    request: ProgramUpdate,
    db: Session = Depends(get_db),
    user_info: dict = Depends(get_current_user),
):
    return update_program_service(program_id, request.model_dump(exclude_unset=True, exclude_none=True), db, user_info)


@router.delete("/delete_program")
def delete_program(
    program_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(get_current_user),
):
    return delete_program_service(program_id, db, user_info)
