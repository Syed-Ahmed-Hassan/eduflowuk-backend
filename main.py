from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from database import SessionLocal, engine
from app.models.database_model import Base
from app.schema_upgrade import upgrade_existing_schema
from app.seed import seed_launch_data
from app.settings import settings
from app.utils.auth_utils import ensure_default_roles
from app.API.v1.accommodation_router import router as accommodation_router
from app.API.v1.admission_router import router as admission_router
from app.API.v1.advisor_router import router as advisor_router
from app.API.v1.ambassador_router import router as ambassador_router
from app.API.v1.application_router import router as application_router
from app.API.v1.auth_router import router as auth_router
from app.API.v1.contact_router import router as contact_router
from app.API.v1.cost_router import cost_router, rate_router
from app.API.v1.country_rule_router import router as country_rule_router
from app.API.v1.dashboard_router import router as dashboard_router
from app.API.v1.document_router import router as document_router
from app.API.v1.eligibility_router import router as eligibility_router
from app.API.v1.enquiry_router import router as enquiry_router
from app.API.v1.faculty_router import router as faculty_router
from app.API.v1.fees_funding_router import router as fees_funding_router
from app.API.v1.international_info_router import router as international_info_router
from app.API.v1.notification_router import router as notification_router
from app.API.v1.program_intake_router import router as program_intake_router
from app.API.v1.program_requirement_router import router as program_requirement_router
from app.API.v1.program_router import router as program_router
from app.API.v1.research_area_router import router as research_area_router
from app.API.v1.review_router import router as review_router
from app.API.v1.scholarship_router import router as scholarship_router
from app.API.v1.shortlist_router import router as shortlist_router
from app.API.v1.student_life_router import router as student_life_router
from app.API.v1.student_profile_router import router as student_profile_router
from app.API.v1.university_media_router import router as university_media_router
from app.API.v1.university_router import router as university_router
from app.API.v1.university_staff_router import router as university_staff_router
from app.API.v1.visa_router import router as visa_router

app = FastAPI(title="EduFlow UK - University Admission API")

Base.metadata.create_all(bind=engine)
upgrade_existing_schema()

db = SessionLocal()
try:
    ensure_default_roles(db)
    seed_launch_data(db)
finally:
    db.close()

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(IntegrityError)
async def integrity_error_handler(request: Request, exc: IntegrityError):
    _ = request
    _ = exc
    return JSONResponse(status_code=422, content={"detail": "Invalid related record or duplicate value"})


app.include_router(auth_router)
app.include_router(university_router)
app.include_router(university_media_router)
app.include_router(faculty_router)
app.include_router(program_router)
app.include_router(program_requirement_router)
app.include_router(scholarship_router)
app.include_router(accommodation_router)
app.include_router(student_life_router)
app.include_router(research_area_router)
app.include_router(admission_router)
app.include_router(international_info_router)
app.include_router(fees_funding_router)
app.include_router(contact_router)
app.include_router(review_router)
app.include_router(university_staff_router)
app.include_router(student_profile_router)
app.include_router(program_intake_router)
app.include_router(country_rule_router)
app.include_router(eligibility_router)
app.include_router(cost_router)
app.include_router(rate_router)
app.include_router(shortlist_router)
app.include_router(application_router)
app.include_router(document_router)
app.include_router(visa_router)
app.include_router(notification_router)
app.include_router(enquiry_router)
app.include_router(dashboard_router)
app.include_router(ambassador_router)
app.include_router(advisor_router)


@app.get("/")
def health_check():
    return {"status": "ok", "service": "university-admission-api"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
