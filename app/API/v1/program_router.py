from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.program.schemas import ProgramCreate, ProgramUpdate
from app.services.program_services import (
    compare_programs_service,
    create_program_service,
    delete_program_service,
    get_all_program_service,
    get_program_details_service,
    search_programs_service,
    update_program_service,
)
from app.utils.current_user import get_current_user, get_current_user_optional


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
    university_id: int | None = None,
    faculty_id: int | None = None,
    db: Session = Depends(get_db),
    user_info: dict | None = Depends(get_current_user_optional),
):
    return get_all_program_service(db, page, limit, user_info, university_id, faculty_id)


@router.get("/search_programs")
def search_programs(
    q: str | None = None,
    university_id: int | None = None,
    faculty_id: int | None = None,
    degree_level: list[str] | None = Query(None),
    subject_area: list[str] | None = Query(None),
    campus: str | None = None,
    mode: str | None = None,
    intake: str | None = None,
    fee_status: str | None = None,
    max_fee: float | None = None,
    max_ielts: float | None = None,
    open_only: bool = False,
    sort: str | None = None,
    page: int = 1,
    limit: int = 10,
    db: Session = Depends(get_db),
):
    return search_programs_service(
        db,
        {
            "q": q,
            "university_id": university_id,
            "faculty_id": faculty_id,
            "degree_level": degree_level,
            "subject_area": subject_area,
            "campus": campus,
            "mode": mode,
            "intake": intake,
            "fee_status": fee_status,
            "max_fee": max_fee,
            "max_ielts": max_ielts,
            "open_only": open_only,
            "sort": sort,
            "page": page,
            "limit": limit,
        },
    )


@router.get("/compare_programs")
def compare_programs(program_ids: str, db: Session = Depends(get_db)):
    ids = [int(value) for value in program_ids.split(",") if value.strip()]
    return compare_programs_service(db, ids)


@router.get("/get_program_details")
def get_program_details(
    program_id: int,
    db: Session = Depends(get_db),
    user_info: dict | None = Depends(get_current_user_optional),
):
    return get_program_details_service(program_id, db, user_info)


@router.put("/update_program")
def update_program(
    program_id: int,
    request: ProgramUpdate,
    db: Session = Depends(get_db),
    user_info: dict = Depends(get_current_user),
):
    return update_program_service(program_id, request.model_dump(exclude_unset=True), db, user_info)


@router.delete("/delete_program")
def delete_program(
    program_id: int,
    db: Session = Depends(get_db),
    user_info: dict = Depends(get_current_user),
):
    return delete_program_service(program_id, db, user_info)
