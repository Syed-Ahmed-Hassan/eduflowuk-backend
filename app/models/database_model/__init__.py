from database import Base
from app.models.database_model.accommodation_model import Accommodation
from app.models.database_model.admission_model import Admission
from app.models.database_model.ambassador_model import Ambassador
from app.models.database_model.analytics_model import AnalyticsEvent
from app.models.database_model.application_model import Application, ApplicationHistory, ApplicationTask
from app.models.database_model.auth_token_model import AuthToken
from app.models.database_model.contact_model import Contact
from app.models.database_model.country_rule_model import CountryRule
from app.models.database_model.document_model import StudentDocument
from app.models.database_model.enquiry_model import Enquiry, EnquiryMessage
from app.models.database_model.faculty_model import Faculty
from app.models.database_model.fees_funding_model import FeesFunding
from app.models.database_model.international_info_model import InternationalInfo
from app.models.database_model.notification_model import Notification, NotificationPreference
from app.models.database_model.program_intake_model import ProgramIntake
from app.models.database_model.program_model import Program
from app.models.database_model.program_requirement_model import ProgramRequirement
from app.models.database_model.rate_model import Rate
from app.models.database_model.research_area_model import ResearchArea
from app.models.database_model.review_model import Review
from app.models.database_model.scholarship_model import Scholarship
from app.models.database_model.shortlist_model import Shortlist
from app.models.database_model.staff_model import UniversityStaff
from app.models.database_model.student_life_model import StudentLife
from app.models.database_model.student_profile_model import StudentProfile
from app.models.database_model.university_media_model import UniversityMedia
from app.models.database_model.university_model import University
from app.models.database_model.user_model import User
from app.models.database_model.user_role_model import UserRole
from app.models.database_model.visa_model import VisaItem

__all__ = [
    "Base",
    "User",
    "UserRole",
    "University",
    "UniversityMedia",
    "Faculty",
    "Program",
    "ProgramRequirement",
    "Scholarship",
    "Accommodation",
    "StudentLife",
    "ResearchArea",
    "Admission",
    "InternationalInfo",
    "FeesFunding",
    "Contact",
    "Review",
    "UniversityStaff",
    "AuthToken",
    "StudentProfile",
    "ProgramIntake",
    "CountryRule",
    "Rate",
    "Shortlist",
    "Application",
    "ApplicationTask",
    "ApplicationHistory",
    "StudentDocument",
    "VisaItem",
    "Notification",
    "NotificationPreference",
    "Enquiry",
    "EnquiryMessage",
    "Ambassador",
    "AnalyticsEvent",
]
