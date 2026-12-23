from datetime import date

from fastapi import HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.models.database_model import Faculty, Program, ProgramIntake, ProgramRequirement
from app.utils.catalog import (
    apply_updates,
    ensure_faculty_for_university,
    ensure_university,
    paginate_query,
    require_child_write,
)
from app.utils.crud_helpers import serialize_model
from app.utils.program_utils import serialize_program


def _next_intake(db: Session, program_id: int):
    today = date.today()
    item = (
        db.query(ProgramIntake)
        .filter(ProgramIntake.program_id == program_id, ProgramIntake.status.in_(["open", "upcoming"]))
        .order_by(ProgramIntake.intake.asc())
        .first()
    )
    if item is None:
        item = (
            db.query(ProgramIntake)
            .filter(ProgramIntake.program_id == program_id)
            .order_by(ProgramIntake.intake.desc())
            .first()
        )
    _ = today
    return serialize_model(item) if item else None


def serialize_program_card(db: Session, item: Program) -> dict:
    data = serialize_program(item)
    data["next_intake"] = _next_intake(db, item.id)
    data["faculty_name"] = item.faculty.name if item.faculty else None
    return data


def create_program_service(request: dict, db: Session, user_info: dict | None = None):
    ensure_university(db, request["university_id"])
    require_child_write(db, user_info, request["university_id"])
    ensure_faculty_for_university(db, request.get("faculty_id"), request["university_id"])
    item = Program(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Program created successfully", "program": serialize_program(item)}


def get_all_program_service(
    db: Session,
    page: int = 1,
    limit: int = 10,
    user_info: dict | None = None,
    university_id: int | None = None,
    faculty_id: int | None = None,
):
    query = db.query(Program).options(joinedload(Program.faculty))
    if university_id is not None:
        query = query.filter(Program.university_id == university_id)
    if faculty_id is not None:
        query = query.filter(Program.faculty_id == faculty_id)
    page, limit, total, items = paginate_query(query, page, limit, Program.id.desc())
    return {
        "status": True,
        "message": "Program list fetched successfully",
        "page": page,
        "limit": limit,
        "total": total,
        "programs": [serialize_program(item) for item in items],
    }


def get_program_details_service(program_id: int, db: Session, user_info: dict | None = None):
    item = db.query(Program).options(joinedload(Program.faculty)).filter(Program.id == program_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Program not found")
    from app.models.database_model import AnalyticsEvent

    db.add(AnalyticsEvent(event_type="program_view", university_id=item.university_id, program_id=item.id))
    db.commit()
    return {"status": True, "message": "Program details fetched successfully", "program": serialize_program_card(db, item)}


def update_program_service(program_id: int, request: dict, db: Session, user_info: dict | None = None):
    item = db.query(Program).filter(Program.id == program_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Program not found")
    require_child_write(db, user_info, item.university_id)
    university_id = request.get("university_id", item.university_id)
    if "university_id" in request:
        ensure_university(db, university_id)
        require_child_write(db, user_info, university_id)
    if "faculty_id" in request:
        ensure_faculty_for_university(db, request.get("faculty_id"), university_id)
    apply_updates(item, request)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Program updated successfully", "program": serialize_program(item)}


def delete_program_service(program_id: int, db: Session, user_info: dict | None = None):
    item = db.query(Program).filter(Program.id == program_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Program not found")
    require_child_write(db, user_info, item.university_id)
    db.delete(item)
    db.commit()
    return {"status": True, "message": "Program deleted successfully"}


def search_programs_service(db: Session, filters: dict):
    page = max(int(filters.get("page") or 1), 1)
    limit = min(max(int(filters.get("limit") or 10), 1), 100)
    query = db.query(Program).options(joinedload(Program.faculty)).outerjoin(ProgramRequirement)

    q = filters.get("q")
    if q:
        term = f"%{q.strip()}%"
        query = query.filter(or_(Program.title.ilike(term), Program.description.ilike(term), Program.subject_area.ilike(term)))
    if filters.get("university_id") is not None:
        query = query.filter(Program.university_id == filters["university_id"])
    if filters.get("faculty_id") is not None:
        query = query.filter(Program.faculty_id == filters["faculty_id"])
    if filters.get("degree_level"):
        query = query.filter(Program.degree_level.in_(filters["degree_level"]))
    if filters.get("subject_area"):
        query = query.filter(Program.subject_area.in_(filters["subject_area"]))
    if filters.get("campus"):
        query = query.filter(Program.campus == filters["campus"])
    if filters.get("mode"):
        query = query.filter(Program.mode == filters["mode"])
    if filters.get("max_ielts") is not None:
        query = query.filter(or_(ProgramRequirement.min_ielts.is_(None), ProgramRequirement.min_ielts <= filters["max_ielts"]))
    if filters.get("intake"):
        query = query.join(ProgramIntake, ProgramIntake.program_id == Program.id).filter(ProgramIntake.intake == filters["intake"])
    if filters.get("open_only"):
        query = query.join(ProgramIntake, ProgramIntake.program_id == Program.id).filter(ProgramIntake.status == "open")

    fee_status = filters.get("fee_status")
    max_fee = filters.get("max_fee")
    if max_fee is not None and not fee_status:
        raise HTTPException(status_code=422, detail="max_fee requires fee_status")
    if max_fee is not None:
        fee_column = Program.tuition_fee_home if fee_status == "home" else Program.tuition_fee_international
        query = query.filter(fee_column.isnot(None), fee_column <= max_fee)

    sort = filters.get("sort") or ("relevance" if q else "title")
    if sort == "fee_asc":
        fee_column = Program.tuition_fee_home if fee_status == "home" else Program.tuition_fee_international
        query = query.order_by(fee_column.asc(), Program.title.asc())
    elif sort == "deadline_asc":
        query = query.order_by(Program.application_deadline.asc(), Program.title.asc())
    elif sort == "title":
        query = query.order_by(Program.title.asc())
    else:
        query = query.order_by(Program.id.desc())

    query = query.distinct()
    total = query.count()
    items = query.offset((page - 1) * limit).limit(limit).all()
    return {
        "status": True,
        "message": "Programs fetched successfully",
        "page": page,
        "limit": limit,
        "total": total,
        "programs": [serialize_program_card(db, item) for item in items],
    }


def compare_programs_service(db: Session, program_ids: list[int]):
    if not program_ids:
        raise HTTPException(status_code=422, detail="program_ids is required")
    if len(program_ids) > 4:
        raise HTTPException(status_code=422, detail="Compare up to 4 programs")

    programs = (
        db.query(Program)
        .options(joinedload(Program.faculty), joinedload(Program.requirements), joinedload(Program.intakes))
        .filter(Program.id.in_(program_ids))
        .all()
    )
    found = {item.id: item for item in programs}
    ordered = []
    for program_id in program_ids:
        item = found.get(program_id)
        if item is None:
            raise HTTPException(status_code=404, detail=f"Program {program_id} not found")
        data = serialize_program_card(db, item)
        data["requirements"] = [serialize_model(req) for req in item.requirements]
        data["intakes"] = [serialize_model(intake) for intake in item.intakes]
        ordered.append(data)

    return {
        "status": True,
        "message": "Programs compared successfully",
        "programs": ordered,
    }
