from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from app.models.pydantic_model.platform_schemas import ShortlistAddRequest
from app.services.shortlist_services import add_program_service, get_my_shortlist_service, remove_program_service
from app.utils.current_user import get_current_user

router = APIRouter(prefix="/api/shortlist", tags=["Shortlist"])


@router.post("/add_program")
def add_program(request: ShortlistAddRequest, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return add_program_service(request.program_id, request.note, db, user_info)


@router.get("/get_my_shortlist")
def get_my_shortlist(db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return get_my_shortlist_service(db, user_info)


@router.delete("/remove_program")
def remove_program(program_id: int, db: Session = Depends(get_db), user_info: dict = Depends(get_current_user)):
    return remove_program_service(program_id, db, user_info)
