import json
import urllib.request

from sqlalchemy.orm import Session

from app.models.database_model import Program
from app.services.cost_services import estimate_cost_service
from app.services.eligibility_services import check_program_service
from app.settings import settings
from app.utils.permissions import require_student


def ask_advisor_service(payload: dict, db: Session, user_info: dict):
    require_student(user_info)
    question = payload["question"]
    sources = []
    facts = []

    programs = db.query(Program).filter(Program.title.ilike(f"%{question[:40]}%")).limit(5).all()
    if payload.get("program_id"):
        program = db.query(Program).filter(Program.id == payload["program_id"]).first()
        programs = [program] if program else programs

    for program in programs:
        if program is None:
            continue
        facts.append(
            {
                "program_id": program.id,
                "title": program.title,
                "course_url": program.course_url,
                "last_verified_at": program.last_verified_at.isoformat() if program.last_verified_at else None,
                "tuition_fee_home": str(program.tuition_fee_home) if program.tuition_fee_home is not None else None,
                "tuition_fee_international": str(program.tuition_fee_international) if program.tuition_fee_international is not None else None,
            }
        )
        sources.append({"title": program.title, "url": program.course_url, "checked_at": program.last_verified_at.isoformat() if program.last_verified_at else None})

    eligibility = None
    cost = None
    if payload.get("program_id"):
        try:
            eligibility = check_program_service(db, {"program_id": payload["program_id"]}, user_info)["eligibility"]
        except Exception:
            eligibility = None
        cost = estimate_cost_service(db, {"program_id": payload["program_id"], "fee_status": "unsure"})["cost_estimate"]

    answer = (
        "I can only answer from EduFlow data. "
        + ("No matching published course data was found. Check the official university page. " if not facts else "")
        + "This is guidance only, not admissions or immigration advice."
    )

    if settings.openai_api_key:
        prompt = {
            "model": "gpt-4o-mini",
            "messages": [
                {
                    "role": "system",
                    "content": "You are EduFlow's AI adviser. Use only the supplied JSON facts. Do not predict admission or visas. Do not give personal immigration advice. If data is missing, say so.",
                },
                {"role": "user", "content": json.dumps({"question": question, "facts": facts, "eligibility": eligibility, "cost": cost})},
            ],
        }
        request = urllib.request.Request(
            "https://api.openai.com/v1/chat/completions",
            data=json.dumps(prompt).encode("utf-8"),
            headers={"Authorization": f"Bearer {settings.openai_api_key}", "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                body = json.loads(response.read().decode("utf-8"))
                answer = body["choices"][0]["message"]["content"]
        except Exception:
            pass

    return {
        "status": True,
        "message": "Advisor reply ready",
        "advisor": {
            "answer": answer,
            "sources": sources,
            "eligibility": eligibility,
            "cost_estimate": cost,
            "disclaimer": "You are talking to an AI. EduFlow is independent and does not make admissions or visa decisions.",
        },
    }
