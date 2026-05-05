from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import engine
from app.models.database_model import Base
from app.API.v1.accommodation_router import router as accommodation_router
from app.API.v1.admission_router import router as admission_router
from app.API.v1.auth_router import router as auth_router
from app.API.v1.contact_router import router as contact_router
from app.API.v1.faculty_router import router as faculty_router
from app.API.v1.fees_funding_router import router as fees_funding_router
from app.API.v1.international_info_router import router as international_info_router
from app.API.v1.program_requirement_router import router as program_requirement_router
from app.API.v1.program_router import router as program_router
from app.API.v1.research_area_router import router as research_area_router
from app.API.v1.review_router import router as review_router
from app.API.v1.scholarship_router import router as scholarship_router
from app.API.v1.student_life_router import router as student_life_router
from app.API.v1.university_media_router import router as university_media_router
from app.API.v1.university_router import router as university_router

app = FastAPI(title="Avatare AI Toolkit - University Admission API")

Base.metadata.create_all(bind=engine)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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

@app.get("/")
def health_check():
    return {"status": "ok", "service": "university-admission-api"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
