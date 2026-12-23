"""Seed Swansea launch reference data and official rates."""

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.database_model import CountryRule, Faculty, Rate, University


SWANSEA_SLUG = "swansea-university"


def seed_launch_data(db: Session) -> None:
    _seed_rates(db)
    _seed_swansea(db)
    db.commit()


def _seed_rates(db: Session) -> None:
    seeds = [
        ("student_visa_fee", Decimal("558"), "gbp", date(2026, 4, 8), "https://www.gov.uk/student-visa"),
        ("student_visa_living_cost_outside_london", Decimal("1203"), "gbp_per_month", date(2026, 11, 30), "https://www.gov.uk/student-visa/money"),
        ("health_surcharge_year", Decimal("776"), "gbp_per_year", date(2026, 1, 1), "https://www.gov.uk/healthcare-immigration-application"),
        ("health_surcharge_part_year", Decimal("388"), "gbp", date(2026, 1, 1), "https://www.gov.uk/healthcare-immigration-application"),
    ]
    for key, value, unit, effective_from, source_url in seeds:
        exists = db.query(Rate).filter(Rate.key == key, Rate.effective_from == effective_from).first()
        if exists is None:
            db.add(Rate(key=key, value=value, unit=unit, effective_from=effective_from, source_url=source_url))


def _seed_swansea(db: Session) -> None:
    university = db.query(University).filter(University.slug == SWANSEA_SLUG).first()
    if university is None:
        university = University(
            name="Swansea University",
            slug=SWANSEA_SLUG,
            city="Swansea",
            country="United Kingdom",
            university_type="public",
            website_url="https://www.swansea.ac.uk",
            short_description="Launch university for EduFlow UK.",
            is_verified=False,
        )
        db.add(university)
        db.flush()

    faculties = [
        "Humanities and Social Sciences",
        "Medicine, Health and Life Science",
        "Science and Engineering",
    ]
    for name in faculties:
        exists = db.query(Faculty).filter(Faculty.university_id == university.id, Faculty.name == name).first()
        if exists is None:
            db.add(Faculty(university_id=university.id, name=name))

    rules = [
        (None, None, "fixed", Decimal("4000"), "Default international deposit. Confirm for 2027."),
        ("IN", "Gujarat", "fixed", Decimal("8000"), "Published for September 2026 entry. Confirm for 2027."),
        ("IN", "Andhra Pradesh", "fixed", Decimal("8000"), "Published for September 2026 entry. Confirm for 2027."),
        ("IN", "Telangana", "fixed", Decimal("8000"), "Published for September 2026 entry. Confirm for 2027."),
        ("IN", "Haryana", "full", None, "Full first-year fee. Confirm for 2027."),
        ("IN", "Punjab", "full", None, "Full first-year fee. Confirm for 2027."),
        ("BD", None, "percent", Decimal("50"), "50% of first-year fee. Confirm for 2027."),
        ("CM", None, "percent", Decimal("50"), "50% of first-year fee. Confirm for 2027."),
        ("GH", None, "percent", Decimal("50"), "50% of first-year fee. Confirm for 2027."),
        ("PK", None, "percent", Decimal("50"), "50% of first-year fee. Confirm for 2027."),
        ("AF", None, "full", None, "Full first-year fee. Confirm for 2027."),
    ]
    source = "https://www.swansea.ac.uk/finance-swansea-university/paying-tuition-fees-and-other-information/pay-fees-new-applicant-deposit/"
    for country_code, region, deposit_type, deposit_value, notes in rules:
        exists = (
            db.query(CountryRule)
            .filter(
                CountryRule.university_id == university.id,
                CountryRule.country_code == country_code,
                CountryRule.region == region,
            )
            .first()
        )
        if exists is None:
            db.add(
                CountryRule(
                    university_id=university.id,
                    country_code=country_code,
                    region=region,
                    deposit_type=deposit_type,
                    deposit_value=deposit_value,
                    notes=notes,
                    source_url=source,
                    last_verified_at=datetime(2026, 12, 23),
                    accepted_english_qualifications=[],
                    grade_equivalences=[],
                )
            )
