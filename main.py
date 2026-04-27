from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import engine
from app.models.database_model import Base
from app.API.v1.auth_router import router as auth_router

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

@app.get("/")
def health_check():
    return {"status": "ok", "service": "university-admission-api"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
