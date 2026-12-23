from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from app.services.ambassador_services import get_all_ambassador_service

router = APIRouter(prefix="/api/ambassador", tags=["Ambassador"])


@router.get("/get_all_ambassador")
def get_all_ambassador(page: int = 1, limit: int = 10, university_id: int | None = None, db: Session = Depends(get_db)):
    return get_all_ambassador_service(db, page, limit, university_id)
