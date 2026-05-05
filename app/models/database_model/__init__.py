from database import Base
from app.models.database_model.accommodation_model import Accommodation
from app.models.database_model.admission_model import Admission
from app.models.database_model.contact_model import Contact
from app.models.database_model.faculty_model import Faculty
from app.models.database_model.fees_funding_model import FeesFunding
from app.models.database_model.international_info_model import InternationalInfo
from app.models.database_model.program_model import Program
from app.models.database_model.program_requirement_model import ProgramRequirement
from app.models.database_model.research_area_model import ResearchArea
from app.models.database_model.review_model import Review
from app.models.database_model.scholarship_model import Scholarship
from app.models.database_model.student_life_model import StudentLife
from app.models.database_model.university_media_model import UniversityMedia
from app.models.database_model.university_model import University
from app.models.database_model.user_model import User
from app.models.database_model.user_role_model import UserRole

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
]
