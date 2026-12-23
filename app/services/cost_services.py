from datetime import date
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import Program, Rate
from app.services.country_rule_services import match_country_rule
from app.utils.permissions import require_platform_admin
from app.utils.crud_helpers import serialize_model


DEFAULT_RATES = {
    "student_visa_fee": Decimal("558"),
    "student_visa_living_cost_outside_london": Decimal("1203"),
    "health_surcharge_year": Decimal("776"),
    "health_surcharge_part_year": Decimal("388"),
}


def latest_rate(db: Session, key: str) -> tuple[Decimal, date | None]:
    item = (
        db.query(Rate)
        .filter(Rate.key == key, Rate.effective_from <= date.today())
        .order_by(Rate.effective_from.desc())
        .first()
    )
    if item:
        return Decimal(str(item.value)), item.effective_from
    return DEFAULT_RATES.get(key, Decimal("0")), None


def get_all_rate_service(db: Session):
    items = db.query(Rate).order_by(Rate.key.asc(), Rate.effective_from.desc()).all()
    return {"status": True, "message": "Rates fetched successfully", "rates": [serialize_model(item) for item in items]}


def create_rate_service(request: dict, db: Session, user_info: dict):
    require_platform_admin(user_info)
    item = Rate(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Rate created successfully", "rate": serialize_model(item)}


def _deposit_required(rule, tuition: Decimal) -> Decimal | None:
    if rule is None or rule.deposit_type is None:
        return None
    if rule.deposit_type == "full":
        return tuition
    if rule.deposit_value is None:
        return None
    if rule.deposit_type == "percent":
        return (tuition * Decimal(str(rule.deposit_value)) / Decimal("100")).quantize(Decimal("0.01"))
    return Decimal(str(rule.deposit_value))


def estimate_cost_service(db: Session, payload: dict):
    program = db.query(Program).filter(Program.id == payload["program_id"]).first()
    if program is None:
        raise HTTPException(status_code=404, detail="Program not found")

    fee_status = payload.get("fee_status") or "unsure"
    tuition_value = program.tuition_fee_home if fee_status == "home" else program.tuition_fee_international
    if tuition_value is None and fee_status == "unsure":
        tuition_value = program.tuition_fee_international or program.tuition_fee_home
    tuition = Decimal(str(tuition_value or 0))
    scholarship = Decimal(str(payload.get("scholarship_amount") or 0))
    weeks = int(payload.get("accommodation_weeks") or 0)
    weekly = Decimal(str(payload.get("accommodation_weekly") or 0))
    other_weekly = Decimal(str(payload.get("other_living_weekly") or 0))
    accommodation = weekly * weeks
    other_living = other_weekly * weeks

    needs_visa = bool(payload.get("needs_visa")) and fee_status != "home"
    visa_fee, visa_date = latest_rate(db, "student_visa_fee")
    living_rate, living_date = latest_rate(db, "student_visa_living_cost_outside_london")
    surcharge_year, _ = latest_rate(db, "health_surcharge_year")
    surcharge_part, _ = latest_rate(db, "health_surcharge_part_year")

    months = program.duration_months or 12
    visa_months = months + 4
    years = visa_months // 12
    remainder = visa_months % 12
    surcharge = surcharge_year * years + (surcharge_part if 0 < remainder <= 6 else surcharge_year if remainder > 6 else 0)

    items = [
        {"key": "tuition", "amount": float(tuition), "basis": "First-year fee" if tuition_value is not None else "Fee not published"},
        {"key": "scholarship", "amount": float(scholarship), "basis": "None entered" if scholarship == 0 else "Entered amount"},
        {"key": "accommodation", "amount": float(accommodation), "basis": f"{weeks} weeks at {weekly}"},
        {"key": "other_living", "amount": float(other_living), "basis": f"{weeks} weeks at {other_weekly}"},
    ]
    if needs_visa:
        items.append({"key": "visa_fee", "amount": float(visa_fee), "basis": "GOV.UK rate"})
        items.append({"key": "health_surcharge", "amount": float(surcharge), "basis": f"Estimated {visa_months}-month visa"})

    estimated_total = tuition - scholarship + accommodation + other_living
    if needs_visa:
        estimated_total += visa_fee + surcharge

    deposit_paid = Decimal(str(payload.get("deposit_paid") or 0))
    rule = match_country_rule(db, program.university_id, payload.get("country_code"), payload.get("region"), program.degree_level)
    deposit_required = None if fee_status == "home" else _deposit_required(rule, tuition)
    visa_funds = None
    if needs_visa:
        tuition_remaining = max(Decimal("0"), tuition - scholarship - deposit_paid)
        living_costs = living_rate * min(9, months)
        visa_funds = {
            "tuition_remaining": float(tuition_remaining),
            "living_costs": float(living_costs),
            "total_to_show": float(tuition_remaining + living_costs),
            "hold_days": 28,
        }

    display_currency = payload.get("display_currency") or "GBP"
    display_rate = None
    rate_date = None
    if display_currency != "GBP":
        rate_item = (
            db.query(Rate)
            .filter(Rate.key == f"fx_{display_currency.lower()}", Rate.effective_from <= date.today())
            .order_by(Rate.effective_from.desc())
            .first()
        )
        if rate_item:
            display_rate = float(rate_item.value)
            rate_date = rate_item.effective_from.isoformat()

    verified = max([d for d in [visa_date, living_date] if d], default=date.today())
    return {
        "status": True,
        "message": "Cost estimated successfully",
        "cost_estimate": {
            "currency": "GBP",
            "items": items,
            "estimated_total": float(estimated_total),
            "deposit_required": None if deposit_required is None else float(deposit_required),
            "visa_funds": visa_funds,
            "display": {"currency": display_currency, "rate": display_rate, "rate_date": rate_date},
            "rates_verified_at": verified.isoformat(),
            "disclaimer": "Estimate only. Check GOV.UK and the university before you pay or apply.",
        },
    }
