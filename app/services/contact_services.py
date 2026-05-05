from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import Contact
from app.utils.contact_utils import serialize_contact


def create_contact_service(request: dict, db: Session, user_info: dict | None = None):
    item = Contact(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {
        "status": True,
        "message": "Contact created successfully",
        "contact": serialize_contact(item),
    }


def get_all_contact_service(db: Session, page: int = 1, limit: int = 10, user_info: dict | None = None):
    page = max(page, 1)
    limit = min(max(limit, 1), 100)

    query = db.query(Contact)
    total = query.count()
    items = query.order_by(Contact.id.desc()).offset((page - 1) * limit).limit(limit).all()

    return {
        "status": True,
        "message": "Contact list fetched successfully",
        "page": page,
        "limit": limit,
        "total": total,
        "contacts": [serialize_contact(item) for item in items],
    }


def get_contact_details_service(contact_id: int, db: Session, user_info: dict | None = None):
    item = db.query(Contact).filter(Contact.id == contact_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Contact not found")

    return {
        "status": True,
        "message": "Contact details fetched successfully",
        "contact": serialize_contact(item),
    }


def update_contact_service(contact_id: int, request: dict, db: Session, user_info: dict | None = None):
    item = db.query(Contact).filter(Contact.id == contact_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Contact not found")

    for key, value in request.items():
        if hasattr(item, key):
            setattr(item, key, value)

    db.commit()
    db.refresh(item)

    return {
        "status": True,
        "message": "Contact updated successfully",
        "contact": serialize_contact(item),
    }


def delete_contact_service(contact_id: int, db: Session, user_info: dict | None = None):
    item = db.query(Contact).filter(Contact.id == contact_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Contact not found")

    db.delete(item)
    db.commit()

    return {
        "status": True,
        "message": "Contact deleted successfully",
    }
