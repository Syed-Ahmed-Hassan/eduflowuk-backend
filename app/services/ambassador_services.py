from sqlalchemy.orm import Session

from app.models.database_model import Ambassador
from app.utils.catalog import paginate_query
from app.utils.crud_helpers import serialize_model


def get_all_ambassador_service(db: Session, page: int = 1, limit: int = 10, university_id: int | None = None):
    query = db.query(Ambassador).filter(Ambassador.is_verified.is_(True))
    if university_id is not None:
        query = query.filter(Ambassador.university_id == university_id)
    page, limit, total, items = paginate_query(query, page, limit, Ambassador.id.desc())
    return {
        "status": True,
        "message": "Ambassadors fetched successfully",
        "page": page,
        "limit": limit,
        "total": total,
        "ambassadors": [serialize_model(item) for item in items],
    }
