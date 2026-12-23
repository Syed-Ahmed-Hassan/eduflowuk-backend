from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from database import get_db
from app.services.dashboard_services import get_university_summary_service
from app.utils.current_user import get_current_user

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/get_university_summary")
def get_university_summary(
    university_id: int,
    from_: str | None = Query(None, alias="from"),
    to: str | None = None,
    db: Session = Depends(get_db),
    user_info: dict = Depends(get_current_user),
):
    return get_university_summary_service(db, user_info, university_id, from_, to)
