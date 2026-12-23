from collections import Counter
from datetime import datetime
from statistics import median

from sqlalchemy.orm import Session, joinedload

from app.models.database_model import AnalyticsEvent, Application, Enquiry, EnquiryMessage, Program, Shortlist, StudentProfile
from app.utils.catalog import require_child_write


def _hide_small(rows: list[dict], key: str) -> list[dict]:
    return [row for row in rows if row.get(key, 0) >= 10]


def get_university_summary_service(db: Session, user_info: dict, university_id: int, from_date: str | None, to_date: str | None):
    require_child_write(db, user_info, university_id)
    start = datetime.fromisoformat(from_date) if from_date else None
    end = datetime.fromisoformat(to_date) if to_date else None

    def in_range(query, column):
        if start:
            query = query.filter(column >= start)
        if end:
            query = query.filter(column <= end)
        return query

    views = in_range(db.query(AnalyticsEvent).filter(AnalyticsEvent.university_id == university_id, AnalyticsEvent.event_type == "program_view"), AnalyticsEvent.created_at).all()
    checks = in_range(db.query(AnalyticsEvent).filter(AnalyticsEvent.university_id == university_id, AnalyticsEvent.event_type == "eligibility_check"), AnalyticsEvent.created_at).all()
    shortlists = db.query(Shortlist).join(Program, Program.id == Shortlist.program_id).filter(Program.university_id == university_id).count()
    enquiries = in_range(db.query(Enquiry).filter(Enquiry.university_id == university_id), Enquiry.created_at).all()
    applications = (
        db.query(Application)
        .join(Program, Program.id == Application.program_id)
        .filter(Program.university_id == university_id)
        .count()
    )

    reply_hours = []
    for enquiry in db.query(Enquiry).options(joinedload(Enquiry.messages)).filter(Enquiry.university_id == university_id).all():
        staff_reply = next((message for message in enquiry.messages if message.author_uuid != enquiry.user_uuid), None)
        if staff_reply:
            reply_hours.append((staff_reply.created_at - enquiry.created_at).total_seconds() / 3600)

    view_counts = Counter(event.program_id for event in views if event.program_id)
    top_programs = []
    for program_id, count in view_counts.most_common(5):
        program = db.query(Program).filter(Program.id == program_id).first()
        if program:
            top_programs.append({"program_id": program_id, "title": program.title, "views": count})

    country_counts = Counter()
    for event in checks:
        if event.country_code:
            country_counts[event.country_code] += 1
        elif event.user_uuid:
            profile = db.query(StudentProfile).filter(StudentProfile.user_uuid == event.user_uuid).first()
            if profile and profile.nationality:
                country_counts[profile.nationality] += 1

    unmet = Counter(event.criterion_key for event in checks if event.criterion_key)

    return {
        "status": True,
        "message": "University summary fetched successfully",
        "summary": {
            "program_views": len(views),
            "shortlists": shortlists,
            "eligibility_checks": len(checks),
            "enquiries": len(enquiries),
            "median_reply_hours": None if not reply_hours else round(median(reply_hours), 1),
            "applications_reported": applications,
            "top_programs": top_programs,
            "by_country": _hide_small([{"country_code": code, "students": count} for code, count in country_counts.items()], "students"),
            "common_unmet_criteria": [{"key": key, "count": count} for key, count in unmet.most_common()],
        },
    }
