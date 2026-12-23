from fastapi import HTTPException
from sqlalchemy.orm import Session


def get_or_404(db: Session, model, item_id, label: str, id_field: str = "id"):
    item = db.query(model).filter(getattr(model, id_field) == item_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail=f"{label} not found")
    return item


def paginate(query, page: int = 1, limit: int = 10):
    page = max(page, 1)
    limit = min(max(limit, 1), 100)
    total = query.count()
    items = query.offset((page - 1) * limit).limit(limit).all()
    return page, limit, total, items
