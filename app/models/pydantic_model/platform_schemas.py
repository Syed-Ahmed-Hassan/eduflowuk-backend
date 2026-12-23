from datetime import date, datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, EmailStr, Field


class InviteStaffRequest(BaseModel):
    university_id: int
    email: EmailStr


class AcceptInviteRequest(BaseModel):
    token: str


class QualificationIn(BaseModel):
    level: str
    title: str
    country: str
    institution: str | None = None
    grade: str
    grade_scale: str | None = None
    completed_on: date | None = None
    is_predicted: bool = False


class EnglishTestIn(BaseModel):
    type: Literal["ielts-academic", "toefl-ibt", "pte-academic", "cambridge", "oet", "other"]
    overall: float
    listening: float | None = None
    reading: float | None = None
    writing: float | None = None
    speaking: float | None = None
    taken_on: date


class StudentProfileUpdate(BaseModel):
    nationality: str | None = None
    country_of_residence: str | None = None
    region: str | None = None
    fee_status: Literal["home", "international", "unsure"] | None = None
    needs_visa: bool | None = None
    target_level: str | None = None
    target_intake: str | None = None
    subject_interests: list[str] | None = None
    budget_total: Decimal | None = None
    budget_currency: str | None = None
    qualifications: list[QualificationIn] | None = None
    english_tests: list[EnglishTestIn] | None = None
    study_gap_months: int | None = None
    previous_visa_refusal: bool | None = None


class ProgramIntakeCreate(BaseModel):
    program_id: int
    intake: str
    start_date: date | None = None
    status: Literal["upcoming", "open", "closed", "full"] | None = None
    application_deadline_home: date | None = None
    application_deadline_international: date | None = None
    document_deadline_international: date | None = None
    deposit_deadline_international: date | None = None
    deadline_source: Literal["standard", "course"] | None = None
    source_url: str | None = None
    last_verified_at: datetime | None = None


class ProgramIntakeUpdate(BaseModel):
    program_id: int | None = None
    intake: str | None = None
    start_date: date | None = None
    status: Literal["upcoming", "open", "closed", "full"] | None = None
    application_deadline_home: date | None = None
    application_deadline_international: date | None = None
    document_deadline_international: date | None = None
    deposit_deadline_international: date | None = None
    deadline_source: Literal["standard", "course"] | None = None
    source_url: str | None = None
    last_verified_at: datetime | None = None


class CountryRuleCreate(BaseModel):
    university_id: int
    country_code: str | None = None
    region: str | None = None
    degree_level: str | None = None
    deposit_type: Literal["fixed", "percent", "full"] | None = None
    deposit_value: Decimal | None = None
    accepted_english_qualifications: list[Any] | dict[str, Any] | None = None
    grade_equivalences: list[Any] | dict[str, Any] | None = None
    notes: str | None = None
    source_url: str | None = None
    last_verified_at: datetime | None = None


class CountryRuleUpdate(BaseModel):
    university_id: int | None = None
    country_code: str | None = None
    region: str | None = None
    degree_level: str | None = None
    deposit_type: Literal["fixed", "percent", "full"] | None = None
    deposit_value: Decimal | None = None
    accepted_english_qualifications: list[Any] | dict[str, Any] | None = None
    grade_equivalences: list[Any] | dict[str, Any] | None = None
    notes: str | None = None
    source_url: str | None = None
    last_verified_at: datetime | None = None


class EligibilityCheckRequest(BaseModel):
    program_id: int
    intake: str | None = None
    student_profile: dict[str, Any] | None = None


class EligibilityMatchRequest(BaseModel):
    student_profile: dict[str, Any] | None = None
    q: str | None = None
    university_id: int | None = None
    faculty_id: int | None = None
    degree_level: list[str] | None = None
    subject_area: list[str] | None = None
    campus: str | None = None
    mode: str | None = None
    intake: str | None = None
    fee_status: str | None = None
    max_fee: float | None = None
    max_ielts: float | None = None
    open_only: bool = False
    sort: str | None = None
    page: int = 1
    limit: int = 10


class CostEstimateRequest(BaseModel):
    program_id: int
    intake: str | None = None
    fee_status: Literal["home", "international", "unsure"] = "unsure"
    needs_visa: bool | None = None
    country_code: str | None = None
    region: str | None = None
    scholarship_amount: Decimal = Decimal("0")
    deposit_paid: Decimal = Decimal("0")
    accommodation_weekly: Decimal | None = None
    accommodation_weeks: int | None = None
    other_living_weekly: Decimal | None = None
    display_currency: str | None = None


class RateCreate(BaseModel):
    key: str
    value: Decimal
    unit: str
    effective_from: date
    source_url: str | None = None


class ShortlistAddRequest(BaseModel):
    program_id: int
    note: str | None = None


class ApplicationCreate(BaseModel):
    program_id: int
    program_intake_id: int


class ApplicationUpdate(BaseModel):
    status: str | None = None
    external_reference: str | None = None
    notes: str | None = None


class ApplicationTaskUpdate(BaseModel):
    is_done: bool


class DocumentUploadRequest(BaseModel):
    document_type: Literal["transcript", "certificate", "english-test", "personal-statement", "cv", "reference", "other"]
    file_name: str
    content_type: str
    size_bytes: int = Field(gt=0, le=10 * 1024 * 1024)


class DocumentConfirmRequest(BaseModel):
    document_id: int


class VisaItemUpdate(BaseModel):
    is_done: bool


class NotificationPreferenceUpdate(BaseModel):
    deadline_email: bool | None = None
    marketing_email: bool | None = None


class EnquiryCreate(BaseModel):
    university_id: int
    program_id: int | None = None
    subject: str
    message: str
    share_profile: bool = False


class EnquiryReply(BaseModel):
    message: str


class EnquiryStatusUpdate(BaseModel):
    status: Literal["new", "in_progress", "answered", "closed"]


class AdvisorAskRequest(BaseModel):
    question: str
    program_id: int | None = None
