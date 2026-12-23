from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import Contact
from app.utils.catalog import apply_updates, ensure_university, list_response, paginate_query, require_child_write
from app.utils.contact_utils import serialize_contact


def create_contact_service(request: dict, db: Session, user_info: dict | None = None):
    ensure_university(db, request["university_id"])
    require_child_write(db, user_info, request["university_id"])
    item = Contact(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Contact created successfully", "contact": serialize_contact(item)}


def get_all_contact_service(db: Session, page: int = 1, limit: int = 10, user_info: dict | None = None, university_id: int | None = None):
    query = db.query(Contact)
    if university_id is not None:
        query = query.filter(Contact.university_id == university_id)
    page, limit, total, items = paginate_query(query, page, limit, Contact.id.desc())
    return list_response("Contact list fetched successfully", page, limit, total, "contacts", items)


def get_contact_details_service(contact_id: int, db: Session, user_info: dict | None = None):
    item = db.query(Contact).filter(Contact.id == contact_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Contact not found")
    return {"status": True, "message": "Contact details fetched successfully", "contact": serialize_contact(item)}


def update_contact_service(contact_id: int, request: dict, db: Session, user_info: dict | None = None):
    item = db.query(Contact).filter(Contact.id == contact_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Contact not found")
    require_child_write(db, user_info, item.university_id)
    apply_updates(item, request)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Contact updated successfully", "contact": serialize_contact(item)}


def delete_contact_service(contact_id: int, db: Session, user_info: dict | None = None):
    item = db.query(Contact).filter(Contact.id == contact_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Contact not found")
    require_child_write(db, user_info, item.university_id)
    db.delete(item)
    db.commit()
    return {"status": True, "message": "Contact deleted successfully"}
