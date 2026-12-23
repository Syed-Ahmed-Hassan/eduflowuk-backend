from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload

from app.models.database_model import (
    Application,
    ApplicationHistory,
    ApplicationTask,
    Program,
    ProgramIntake,
    ProgramRequirement,
    StudentProfile,
    VisaItem,
)
from app.utils.crud_helpers import serialize_model
from app.utils.permissions import require_student

ALLOWED_STATUSES = {
    "planning",
    "submitted",
    "conditional_offer",
    "unconditional_offer",
    "accepted",
    "deposit_paid",
    "cas_received",
    "visa_applied",
    "visa_granted",
    "enrolled",
    "rejected",
    "withdrawn",
    "visa_refused",
}

VISA_ITEMS = [
    ("cas_received", "CAS received", "https://www.gov.uk/student-visa"),
    ("money_held", "Money held for 28 days", "https://www.gov.uk/student-visa/money"),
    ("passport", "Valid passport", "https://www.gov.uk/student-visa"),
    ("english_evidence", "English evidence", "https://www.gov.uk/student-visa"),
    ("tb_test", "TB test if required", "https://www.gov.uk/tb-test-visa"),
    ("atas", "ATAS if required", "https://www.gov.uk/guidance/academic-technology-approval-scheme"),
    ("health_surcharge", "Health surcharge paid", "https://www.gov.uk/healthcare-immigration-application"),
    ("visa_form", "Visa form submitted", "https://www.gov.uk/student-visa"),
    ("biometrics", "Biometrics booked", "https://www.gov.uk/student-visa"),
]


def _owned_application(db: Session, application_id: int, user_uuid: str) -> Application:
    item = (
        db.query(Application)
        .options(joinedload(Application.tasks), joinedload(Application.history), joinedload(Application.visa_items))
        .filter(Application.id == application_id, Application.user_uuid == user_uuid)
        .first()
    )
    if item is None:
        raise HTTPException(status_code=404, detail="Application not found")
    return item


def _serialize_application(item: Application) -> dict:
    data = serialize_model(item)
    data["tasks"] = [serialize_model(task) for task in item.tasks]
    data["history"] = [serialize_model(entry) for entry in item.history]
    return data


def create_application_service(payload: dict, db: Session, user_info: dict):
    require_student(user_info)
    program = db.query(Program).filter(Program.id == payload["program_id"]).first()
    intake = db.query(ProgramIntake).filter(ProgramIntake.id == payload["program_intake_id"]).first()
    if program is None or intake is None or intake.program_id != program.id:
        raise HTTPException(status_code=404, detail="Program or intake not found")

    item = Application(
        user_uuid=user_info["uuid"],
        program_id=program.id,
        program_intake_id=intake.id,
        status="planning",
    )
    db.add(item)
    db.flush()
    db.add(ApplicationHistory(application_id=item.id, from_status=None, to_status="planning"))

    profile = db.query(StudentProfile).filter(StudentProfile.user_uuid == user_info["uuid"]).first()
    fee_status = profile.fee_status if profile else "unsure"
    requirement = db.query(ProgramRequirement).filter(ProgramRequirement.program_id == program.id).first()

    tasks = [
        ApplicationTask(application_id=item.id, title="Submit application", due_date=intake.application_deadline_home if fee_status == "home" else intake.application_deadline_international, source="intake"),
        ApplicationTask(application_id=item.id, title="Prepare required documents", due_date=intake.document_deadline_international if fee_status != "home" else None, source="requirement"),
    ]
    if requirement and requirement.english_language_required:
        tasks.append(ApplicationTask(application_id=item.id, title="Provide English test evidence", source="requirement"))
    if fee_status != "home":
        tasks.append(ApplicationTask(application_id=item.id, title="Pay deposit if required", due_date=intake.deposit_deadline_international, source="intake"))
    db.add_all(tasks)

    if profile and profile.needs_visa:
        for key, title, url in VISA_ITEMS:
            if key == "atas" and not (requirement and requirement.atas_required):
                continue
            db.add(VisaItem(application_id=item.id, key=key, title=title, source_url=url))

    db.commit()
    item = _owned_application(db, item.id, user_info["uuid"])
    return {"status": True, "message": "Application created successfully", "application": _serialize_application(item)}


def get_my_applications_service(db: Session, user_info: dict):
    require_student(user_info)
    items = (
        db.query(Application)
        .options(joinedload(Application.tasks), joinedload(Application.history))
        .filter(Application.user_uuid == user_info["uuid"])
        .order_by(Application.id.desc())
        .all()
    )
    return {"status": True, "message": "Applications fetched successfully", "applications": [_serialize_application(item) for item in items]}


def get_application_details_service(application_id: int, db: Session, user_info: dict):
    require_student(user_info)
    item = _owned_application(db, application_id, user_info["uuid"])
    return {"status": True, "message": "Application details fetched successfully", "application": _serialize_application(item)}


def update_application_service(application_id: int, payload: dict, db: Session, user_info: dict):
    require_student(user_info)
    item = _owned_application(db, application_id, user_info["uuid"])
    if "status" in payload and payload["status"] is not None:
        if payload["status"] not in ALLOWED_STATUSES:
            raise HTTPException(status_code=422, detail="Invalid application status")
        if payload["status"] != item.status:
            db.add(ApplicationHistory(application_id=item.id, from_status=item.status, to_status=payload["status"]))
            item.status = payload["status"]
    if "external_reference" in payload:
        item.external_reference = payload["external_reference"]
    if "notes" in payload:
        item.notes = payload["notes"]
    db.commit()
    item = _owned_application(db, application_id, user_info["uuid"])
    return {"status": True, "message": "Application updated successfully", "application": _serialize_application(item)}


def update_task_service(application_task_id: int, is_done: bool, db: Session, user_info: dict):
    require_student(user_info)
    task = db.query(ApplicationTask).filter(ApplicationTask.id == application_task_id).first()
    if task is None:
        raise HTTPException(status_code=404, detail="Application task not found")
    _owned_application(db, task.application_id, user_info["uuid"])
    task.is_done = is_done
    db.commit()
    db.refresh(task)
    return {"status": True, "message": "Task updated successfully", "application_task": serialize_model(task)}


def delete_application_service(application_id: int, db: Session, user_info: dict):
    require_student(user_info)
    item = _owned_application(db, application_id, user_info["uuid"])
    db.delete(item)
    db.commit()
    return {"status": True, "message": "Application deleted successfully"}
