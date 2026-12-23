from datetime import date, datetime
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import AnalyticsEvent, Program, ProgramIntake, ProgramRequirement
from app.services.program_services import search_programs_service
from app.services.student_profile_services import load_profile_payload


DISCLAIMER = "This is guidance only. The university makes all admissions decisions."


def _as_date(value):
    if value is None:
        return None
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if isinstance(value, datetime):
        return value.date()
    return date.fromisoformat(str(value)[:10])


def _ielts_test(profile: dict) -> dict | None:
    tests = profile.get("english_tests") or []
    for test in tests:
        if (test.get("type") or "").startswith("ielts"):
            return test
    return tests[0] if tests else None


def _academic_criterion(requirement: ProgramRequirement | None, profile: dict) -> dict:
    qualifications = profile.get("qualifications") or []
    if requirement is None or (
        requirement.min_gpa is None and not requirement.min_degree_class and requirement.min_ucas_points is None
    ):
        return {
            "key": "academic",
            "outcome": "unknown",
            "required": None,
            "provided": None,
            "message": "Published academic requirements are not available for this course.",
        }
    if not qualifications:
        return {
            "key": "academic",
            "outcome": "unknown",
            "required": requirement.min_degree_class or (f"GPA {requirement.min_gpa}" if requirement.min_gpa else None),
            "provided": None,
            "message": "Add your qualifications so we can compare them with the published requirements.",
        }

    latest = qualifications[0]
    provided = f"{latest.get('grade')} / {latest.get('grade_scale')}" if latest.get("grade_scale") else str(latest.get("grade"))
    required = requirement.min_degree_class or (f"GPA {requirement.min_gpa}" if requirement.min_gpa else f"{requirement.min_ucas_points} UCAS points")

    if requirement.min_gpa is not None and latest.get("grade") and latest.get("grade_scale") in {"4.0", "5.0", "10.0", None}:
        try:
            grade = Decimal(str(latest.get("grade")))
            scale = Decimal(str(latest.get("grade_scale") or "4.0"))
            normalised = (grade / scale) * Decimal("4.0")
            if normalised + Decimal("0.05") < Decimal(str(requirement.min_gpa)):
                return {"key": "academic", "outcome": "not_met", "required": required, "provided": provided, "message": "Your grade is below the published minimum."}
            if normalised < Decimal(str(requirement.min_gpa)) + Decimal("0.2"):
                return {"key": "academic", "outcome": "close", "required": required, "provided": provided, "message": "Your grade is close to the published minimum."}
            return {"key": "academic", "outcome": "needs_review", "required": required, "provided": provided, "message": "The university will need to confirm how your grade converts."}
        except Exception:
            pass

    return {
        "key": "academic",
        "outcome": "needs_review",
        "required": required,
        "provided": provided,
        "message": "The university will need to confirm how your grade converts.",
    }


def _english_criterion(requirement: ProgramRequirement | None, profile: dict, start_date: date | None) -> dict:
    if requirement is None or requirement.english_language_required is False:
        return {"key": "english", "outcome": "met", "required": None, "provided": None, "message": "This course does not list an English test requirement."}
    if requirement.min_ielts is None and requirement.min_toefl is None:
        return {"key": "english", "outcome": "unknown", "required": None, "provided": None, "message": "Published English requirements are not available."}

    test = _ielts_test(profile)
    required = f"IELTS {requirement.min_ielts} overall" if requirement.min_ielts is not None else f"TOEFL {requirement.min_toefl}"
    if test is None:
        return {"key": "english", "outcome": "unknown", "required": required, "provided": None, "message": "Add an English test result."}

    provided = f"{test.get('type')} {test.get('overall')} overall"
    taken_on = _as_date(test.get("taken_on"))
    compare_date = start_date or date.today()
    if taken_on and (compare_date - taken_on).days > 730:
        return {"key": "english", "outcome": "not_met", "required": required, "provided": provided, "message": "This English test will be more than 2 years old by the course start date."}

    overall = Decimal(str(test.get("overall") or 0))
    minimum = Decimal(str(requirement.min_ielts or 0))
    component_min = Decimal(str(requirement.min_ielts_component)) if requirement.min_ielts_component is not None else None
    components = [test.get(key) for key in ("listening", "reading", "writing", "speaking")]
    if component_min is not None and any(value is not None and Decimal(str(value)) < component_min for value in components):
        return {"key": "english", "outcome": "close", "required": required, "provided": provided, "message": "One component is below the published minimum. A pre-sessional English course may help."}
    if requirement.min_ielts is not None and overall < minimum:
        if overall + Decimal("0.5") >= minimum:
            return {"key": "english", "outcome": "close", "required": required, "provided": provided, "message": "Your score is close. Consider a pre-sessional English course."}
        return {"key": "english", "outcome": "not_met", "required": required, "provided": provided, "message": "Your English score is below the published requirement."}
    return {"key": "english", "outcome": "met", "required": required, "provided": provided, "message": "Your overall score meets the requirement."}


def _deadline_criterion(intake: ProgramIntake | None, fee_status: str | None) -> dict:
    if intake is None:
        return {"key": "deadline", "outcome": "unknown", "required": None, "provided": None, "message": "No intake dates are published for this course."}
    if intake.status in {"closed", "full"}:
        return {"key": "deadline", "outcome": "not_met", "required": intake.status, "provided": None, "message": "This intake is closed."}
    deadline = intake.application_deadline_home if fee_status == "home" else intake.application_deadline_international
    if deadline and deadline < date.today():
        return {"key": "deadline", "outcome": "not_met", "required": f"Apply by {deadline.isoformat()}", "provided": None, "message": "The application deadline has passed."}
    required = f"Apply by {deadline.isoformat()}" if deadline else None
    return {"key": "deadline", "outcome": "met", "required": required, "provided": None, "message": "Applications are open."}


def _budget_criterion(program: Program, profile: dict) -> dict:
    budget = profile.get("budget_total")
    fee_status = profile.get("fee_status")
    fee = program.tuition_fee_home if fee_status == "home" else program.tuition_fee_international
    if budget is None or fee is None:
        return {"key": "budget", "outcome": "unknown", "required": None, "provided": None if budget is None else f"{profile.get('budget_currency') or 'GBP'} {budget}", "message": "Budget or fee is not published."}
    if Decimal(str(budget)) < Decimal(str(fee)):
        return {"key": "budget", "outcome": "close", "required": str(fee), "provided": f"{profile.get('budget_currency') or 'GBP'} {budget}", "message": "Your budget is below the published tuition fee. This does not make you ineligible."}
    return {"key": "budget", "outcome": "met", "required": str(fee), "provided": f"{profile.get('budget_currency') or 'GBP'} {budget}", "message": "Your budget covers the estimated tuition fee."}


def _overall_result(criteria: list[dict], intake: ProgramIntake | None) -> str:
    deadline = next(item for item in criteria if item["key"] == "deadline")
    academic = next(item for item in criteria if item["key"] == "academic")
    english = next(item for item in criteria if item["key"] == "english")
    if (intake and intake.status in {"closed", "full"}) or deadline["outcome"] == "not_met":
        return "closed"
    if academic["outcome"] == "unknown" or english["outcome"] == "unknown":
        return "need_more_info"
    if academic["outcome"] == "not_met":
        return "unlikely"
    if any(item["outcome"] in {"close", "needs_review", "not_met"} for item in (academic, english, deadline)):
        return "possible"
    if academic["outcome"] == "met" and english["outcome"] == "met" and deadline["outcome"] == "met":
        return "strong"
    return "possible"


def evaluate_program(db: Session, program_id: int, profile: dict, intake_code: str | None) -> dict:
    program = db.query(Program).filter(Program.id == program_id).first()
    if program is None:
        raise HTTPException(status_code=404, detail="Program not found")
    requirement = db.query(ProgramRequirement).filter(ProgramRequirement.program_id == program_id).first()
    intake_query = db.query(ProgramIntake).filter(ProgramIntake.program_id == program_id)
    if intake_code:
        intake_query = intake_query.filter(ProgramIntake.intake == intake_code)
    intake = intake_query.order_by(ProgramIntake.intake.asc()).first()

    criteria = [
        _academic_criterion(requirement, profile),
        _english_criterion(requirement, profile, intake.start_date if intake else None),
        _deadline_criterion(intake, profile.get("fee_status")),
        _budget_criterion(program, profile),
    ]
    result = _overall_result(criteria, intake)
    next_steps = ["Check the entry requirements on the course page"]
    if any(item["outcome"] == "needs_review" for item in criteria):
        next_steps.append("Ask the university to confirm your grade equivalence")
    if any(item["key"] == "english" and item["outcome"] == "close" for item in criteria):
        next_steps.append("Look at pre-sessional English options")

    return {
        "program_id": program_id,
        "result": result,
        "criteria": criteria,
        "next_steps": next_steps,
        "requirements_verified_at": requirement.last_verified_at.isoformat() if requirement and requirement.last_verified_at else None,
        "disclaimer": DISCLAIMER,
    }


def check_program_service(db: Session, payload: dict, user_info: dict | None):
    profile = load_profile_payload(db, user_info, payload.get("student_profile"))
    eligibility = evaluate_program(db, payload["program_id"], profile, payload.get("intake"))
    program = db.query(Program).filter(Program.id == payload["program_id"]).first()
    db.add(
        AnalyticsEvent(
            event_type="eligibility_check",
            university_id=program.university_id if program else None,
            program_id=payload["program_id"],
            user_uuid=user_info.get("uuid") if user_info else None,
            country_code=profile.get("nationality"),
            criterion_key=next((item["key"] for item in eligibility["criteria"] if item["outcome"] in {"not_met", "close", "unknown"}), None),
        )
    )
    db.commit()
    return {"status": True, "message": "Eligibility checked successfully", "eligibility": eligibility}


def match_programs_service(db: Session, payload: dict, user_info: dict | None):
    profile = load_profile_payload(db, user_info, payload.get("student_profile"))
    search = search_programs_service(db, payload)
    ranked = []
    order = {"strong": 0, "possible": 1, "need_more_info": 2, "unlikely": 3, "closed": 4}
    for program in search["programs"]:
        eligibility = evaluate_program(db, program["id"], profile, payload.get("intake") or profile.get("target_intake"))
        ranked.append({**program, "eligibility": eligibility})
    ranked.sort(key=lambda item: order.get(item["eligibility"]["result"], 9))
    return {
        "status": True,
        "message": "Programs matched successfully",
        "page": search["page"],
        "limit": search["limit"],
        "total": search["total"],
        "programs": ranked,
    }
