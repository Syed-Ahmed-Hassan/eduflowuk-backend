from typing import Any

from sqlalchemy.orm import Session

from app.models.database_model import (
    Accommodation,
    Admission,
    Contact,
    Faculty,
    FeesFunding,
    InternationalInfo,
    Program,
    ProgramRequirement,
    ResearchArea,
    Review,
    Scholarship,
    StudentLife,
    University,
    UniversityMedia,
)


def _create(db: Session, model: type, data: dict[str, Any]):
    obj = model(**data)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def _get_by_id(db: Session, model: type, item_id: int):
    return db.query(model).filter(model.id == item_id).first()


def _list(db: Session, model: type, skip: int = 0, limit: int = 100):
    return db.query(model).offset(skip).limit(limit).all()


def _update(db: Session, model: type, item_id: int, data: dict[str, Any]):
    obj = _get_by_id(db, model, item_id)
    if obj is None:
        return None

    for key, value in data.items():
        if hasattr(obj, key):
            setattr(obj, key, value)

    db.commit()
    db.refresh(obj)
    return obj


def _delete(db: Session, model: type, item_id: int) -> bool:
    obj = _get_by_id(db, model, item_id)
    if obj is None:
        return False

    db.delete(obj)
    db.commit()
    return True


# Universities

def create_university(db: Session, data: dict[str, Any]) -> University:
    return _create(db, University, data)


def get_university_by_id(db: Session, university_id: int) -> University | None:
    return _get_by_id(db, University, university_id)


def list_universities(db: Session, skip: int = 0, limit: int = 100) -> list[University]:
    return _list(db, University, skip, limit)


def update_university(db: Session, university_id: int, data: dict[str, Any]) -> University | None:
    return _update(db, University, university_id, data)


def delete_university(db: Session, university_id: int) -> bool:
    return _delete(db, University, university_id)


# University Media

def create_university_media(db: Session, data: dict[str, Any]) -> UniversityMedia:
    return _create(db, UniversityMedia, data)


def get_university_media_by_id(db: Session, media_id: int) -> UniversityMedia | None:
    return _get_by_id(db, UniversityMedia, media_id)


def list_university_media(db: Session, skip: int = 0, limit: int = 100) -> list[UniversityMedia]:
    return _list(db, UniversityMedia, skip, limit)


def update_university_media(db: Session, media_id: int, data: dict[str, Any]) -> UniversityMedia | None:
    return _update(db, UniversityMedia, media_id, data)


def delete_university_media(db: Session, media_id: int) -> bool:
    return _delete(db, UniversityMedia, media_id)


# Faculties

def create_faculty(db: Session, data: dict[str, Any]) -> Faculty:
    return _create(db, Faculty, data)


def get_faculty_by_id(db: Session, faculty_id: int) -> Faculty | None:
    return _get_by_id(db, Faculty, faculty_id)


def list_faculties(db: Session, skip: int = 0, limit: int = 100) -> list[Faculty]:
    return _list(db, Faculty, skip, limit)


def update_faculty(db: Session, faculty_id: int, data: dict[str, Any]) -> Faculty | None:
    return _update(db, Faculty, faculty_id, data)


def delete_faculty(db: Session, faculty_id: int) -> bool:
    return _delete(db, Faculty, faculty_id)


# Programs

def create_program(db: Session, data: dict[str, Any]) -> Program:
    return _create(db, Program, data)


def get_program_by_id(db: Session, program_id: int) -> Program | None:
    return _get_by_id(db, Program, program_id)


def list_programs(db: Session, skip: int = 0, limit: int = 100) -> list[Program]:
    return _list(db, Program, skip, limit)


def update_program(db: Session, program_id: int, data: dict[str, Any]) -> Program | None:
    return _update(db, Program, program_id, data)


def delete_program(db: Session, program_id: int) -> bool:
    return _delete(db, Program, program_id)


# Program Requirements

def create_program_requirement(db: Session, data: dict[str, Any]) -> ProgramRequirement:
    return _create(db, ProgramRequirement, data)


def get_program_requirement_by_id(db: Session, requirement_id: int) -> ProgramRequirement | None:
    return _get_by_id(db, ProgramRequirement, requirement_id)


def list_program_requirements(db: Session, skip: int = 0, limit: int = 100) -> list[ProgramRequirement]:
    return _list(db, ProgramRequirement, skip, limit)


def update_program_requirement(
    db: Session,
    requirement_id: int,
    data: dict[str, Any],
) -> ProgramRequirement | None:
    return _update(db, ProgramRequirement, requirement_id, data)


def delete_program_requirement(db: Session, requirement_id: int) -> bool:
    return _delete(db, ProgramRequirement, requirement_id)


# Scholarships

def create_scholarship(db: Session, data: dict[str, Any]) -> Scholarship:
    return _create(db, Scholarship, data)


def get_scholarship_by_id(db: Session, scholarship_id: int) -> Scholarship | None:
    return _get_by_id(db, Scholarship, scholarship_id)


def list_scholarships(db: Session, skip: int = 0, limit: int = 100) -> list[Scholarship]:
    return _list(db, Scholarship, skip, limit)


def update_scholarship(db: Session, scholarship_id: int, data: dict[str, Any]) -> Scholarship | None:
    return _update(db, Scholarship, scholarship_id, data)


def delete_scholarship(db: Session, scholarship_id: int) -> bool:
    return _delete(db, Scholarship, scholarship_id)


# Accommodations

def create_accommodation(db: Session, data: dict[str, Any]) -> Accommodation:
    return _create(db, Accommodation, data)


def get_accommodation_by_id(db: Session, accommodation_id: int) -> Accommodation | None:
    return _get_by_id(db, Accommodation, accommodation_id)


def list_accommodations(db: Session, skip: int = 0, limit: int = 100) -> list[Accommodation]:
    return _list(db, Accommodation, skip, limit)


def update_accommodation(db: Session, accommodation_id: int, data: dict[str, Any]) -> Accommodation | None:
    return _update(db, Accommodation, accommodation_id, data)


def delete_accommodation(db: Session, accommodation_id: int) -> bool:
    return _delete(db, Accommodation, accommodation_id)


# Student Life

def create_student_life(db: Session, data: dict[str, Any]) -> StudentLife:
    return _create(db, StudentLife, data)


def get_student_life_by_id(db: Session, student_life_id: int) -> StudentLife | None:
    return _get_by_id(db, StudentLife, student_life_id)


def list_student_life(db: Session, skip: int = 0, limit: int = 100) -> list[StudentLife]:
    return _list(db, StudentLife, skip, limit)


def update_student_life(db: Session, student_life_id: int, data: dict[str, Any]) -> StudentLife | None:
    return _update(db, StudentLife, student_life_id, data)


def delete_student_life(db: Session, student_life_id: int) -> bool:
    return _delete(db, StudentLife, student_life_id)


# Research Areas

def create_research_area(db: Session, data: dict[str, Any]) -> ResearchArea:
    return _create(db, ResearchArea, data)


def get_research_area_by_id(db: Session, research_area_id: int) -> ResearchArea | None:
    return _get_by_id(db, ResearchArea, research_area_id)


def list_research_areas(db: Session, skip: int = 0, limit: int = 100) -> list[ResearchArea]:
    return _list(db, ResearchArea, skip, limit)


def update_research_area(db: Session, research_area_id: int, data: dict[str, Any]) -> ResearchArea | None:
    return _update(db, ResearchArea, research_area_id, data)


def delete_research_area(db: Session, research_area_id: int) -> bool:
    return _delete(db, ResearchArea, research_area_id)


# Admissions

def create_admission(db: Session, data: dict[str, Any]) -> Admission:
    return _create(db, Admission, data)


def get_admission_by_id(db: Session, admission_id: int) -> Admission | None:
    return _get_by_id(db, Admission, admission_id)


def list_admissions(db: Session, skip: int = 0, limit: int = 100) -> list[Admission]:
    return _list(db, Admission, skip, limit)


def update_admission(db: Session, admission_id: int, data: dict[str, Any]) -> Admission | None:
    return _update(db, Admission, admission_id, data)


def delete_admission(db: Session, admission_id: int) -> bool:
    return _delete(db, Admission, admission_id)


# International Info

def create_international_info(db: Session, data: dict[str, Any]) -> InternationalInfo:
    return _create(db, InternationalInfo, data)


def get_international_info_by_id(db: Session, info_id: int) -> InternationalInfo | None:
    return _get_by_id(db, InternationalInfo, info_id)


def list_international_info(db: Session, skip: int = 0, limit: int = 100) -> list[InternationalInfo]:
    return _list(db, InternationalInfo, skip, limit)


def update_international_info(db: Session, info_id: int, data: dict[str, Any]) -> InternationalInfo | None:
    return _update(db, InternationalInfo, info_id, data)


def delete_international_info(db: Session, info_id: int) -> bool:
    return _delete(db, InternationalInfo, info_id)


# Fees Funding

def create_fees_funding(db: Session, data: dict[str, Any]) -> FeesFunding:
    return _create(db, FeesFunding, data)


def get_fees_funding_by_id(db: Session, fees_funding_id: int) -> FeesFunding | None:
    return _get_by_id(db, FeesFunding, fees_funding_id)


def list_fees_funding(db: Session, skip: int = 0, limit: int = 100) -> list[FeesFunding]:
    return _list(db, FeesFunding, skip, limit)


def update_fees_funding(db: Session, fees_funding_id: int, data: dict[str, Any]) -> FeesFunding | None:
    return _update(db, FeesFunding, fees_funding_id, data)


def delete_fees_funding(db: Session, fees_funding_id: int) -> bool:
    return _delete(db, FeesFunding, fees_funding_id)


# Contacts

def create_contact(db: Session, data: dict[str, Any]) -> Contact:
    return _create(db, Contact, data)


def get_contact_by_id(db: Session, contact_id: int) -> Contact | None:
    return _get_by_id(db, Contact, contact_id)


def list_contacts(db: Session, skip: int = 0, limit: int = 100) -> list[Contact]:
    return _list(db, Contact, skip, limit)


def update_contact(db: Session, contact_id: int, data: dict[str, Any]) -> Contact | None:
    return _update(db, Contact, contact_id, data)


def delete_contact(db: Session, contact_id: int) -> bool:
    return _delete(db, Contact, contact_id)


# Reviews

def create_review(db: Session, data: dict[str, Any]) -> Review:
    return _create(db, Review, data)


def get_review_by_id(db: Session, review_id: int) -> Review | None:
    return _get_by_id(db, Review, review_id)


def list_reviews(db: Session, skip: int = 0, limit: int = 100) -> list[Review]:
    return _list(db, Review, skip, limit)


def update_review(db: Session, review_id: int, data: dict[str, Any]) -> Review | None:
    return _update(db, Review, review_id, data)


def delete_review(db: Session, review_id: int) -> bool:
    return _delete(db, Review, review_id)
