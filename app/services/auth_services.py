from fastapi import HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.models.database_model import (
    Application,
    Enquiry,
    Notification,
    NotificationPreference,
    Review,
    Shortlist,
    StudentDocument,
    StudentProfile,
    UniversityStaff,
    User,
    UserRole,
)
from app.utils.auth_utils import (
    create_access_token,
    ensure_default_roles,
    hash_password,
    serialize_user,
    verify_password,
)
from app.utils.email_utils import send_email
from app.utils.permissions import ROLE_PLATFORM_ADMIN, ROLE_STUDENT, require_platform_admin
from app.utils.token_utils import consume_auth_token, create_auth_token


def _student_role(db: Session) -> UserRole:
    role = db.query(UserRole).filter(UserRole.id == ROLE_STUDENT).first()
    if role is None:
        role = db.query(UserRole).filter(UserRole.role_name.in_(["student", "Student"])).first()
    if role is None:
        raise HTTPException(status_code=500, detail="Student role is not configured")
    return role


def signup_user_service(request, db: Session, current_user: dict | None = None):
    ensure_default_roles(db)

    if request.user_role_id not in (None, ROLE_STUDENT):
        raise HTTPException(status_code=400, detail="Public signup can only create a student account")

    existing_user = db.query(User).filter(User.email == request.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="User already exists")

    role = _student_role(db)
    new_user = User(
        full_name=request.full_name,
        email=request.email,
        password_hash=hash_password(request.password),
        role_id=role.id,
        email_verified=False,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    token = create_auth_token(db, "verify_email", user_uuid=new_user.uuid, hours=48)
    send_email(new_user.email, "Verify your EduFlow email", f"Use this token to verify your email: {token}")

    access_token = create_access_token(new_user, role.role_name)
    return {
        "status": True,
        "message": "User registered successfully",
        "access_token": access_token,
        "token_type": "bearer",
        "current_user": serialize_user(new_user),
        "invited_by": current_user.get("uuid") if current_user else None,
    }


def login_user_service(request, db: Session):
    ensure_default_roles(db)

    user = (
        db.query(User)
        .options(joinedload(User.role))
        .filter(User.email == request.email)
        .first()
    )
    if user is None or not verify_password(request.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is inactive")

    token = create_access_token(user, user.role.role_name)
    return {
        "status": True,
        "message": "Login successful",
        "access_token": token,
        "token_type": "bearer",
        "current_user": serialize_user(user),
    }


def get_all_users_service(user_info: dict, db: Session, page: int = 1, limit: int = 10, search: str | None = None):
    require_platform_admin(user_info)

    page = max(page, 1)
    limit = min(max(limit, 1), 100)

    query = db.query(User).options(joinedload(User.role))
    if search:
        term = f"%{search.strip()}%"
        query = query.filter(or_(User.full_name.ilike(term), User.email.ilike(term)))

    total = query.count()
    users = query.order_by(User.created_at.desc()).offset((page - 1) * limit).limit(limit).all()

    return {
        "status": True,
        "message": "Users fetched successfully",
        "page": page,
        "limit": limit,
        "total": total,
        "users": [serialize_user(u) for u in users],
    }


def get_user_details_service(uuid: str, db: Session, user_info: dict):
    user = db.query(User).options(joinedload(User.role)).filter(User.uuid == uuid).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    is_owner = user.uuid == user_info.get("uuid")
    is_admin = user_info.get("role_id") == ROLE_PLATFORM_ADMIN
    if not (is_owner or is_admin):
        raise HTTPException(status_code=403, detail="Not allowed to view this user")

    return {
        "status": True,
        "message": "User details fetched successfully",
        "user": serialize_user(user),
    }


def verify_email_service(token: str, db: Session):
    record = consume_auth_token(db, token, "verify_email")
    if record is None or not record.user_uuid:
        raise HTTPException(status_code=400, detail="Invalid or expired verification token")
    user = db.query(User).filter(User.uuid == record.user_uuid).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    user.email_verified = True
    db.commit()
    return {"status": True, "message": "Email verified successfully"}


def resend_verification_service(user_info: dict, db: Session):
    user = db.query(User).filter(User.uuid == user_info["uuid"]).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    if user.email_verified:
        return {"status": True, "message": "Email is already verified"}
    token = create_auth_token(db, "verify_email", user_uuid=user.uuid, hours=48)
    send_email(user.email, "Verify your EduFlow email", f"Use this token to verify your email: {token}")
    return {"status": True, "message": "Verification email sent"}


def request_password_reset_service(email: str, db: Session):
    user = db.query(User).filter(User.email == email).first()
    if user is not None:
        token = create_auth_token(db, "password_reset", user_uuid=user.uuid, hours=2)
        send_email(user.email, "Reset your EduFlow password", f"Use this token to reset your password: {token}")
    return {"status": True, "message": "If that email exists, a reset link has been sent"}


def reset_password_service(token: str, new_password: str, db: Session):
    record = consume_auth_token(db, token, "password_reset")
    if record is None or not record.user_uuid:
        raise HTTPException(status_code=400, detail="Invalid or expired reset token")
    user = db.query(User).filter(User.uuid == record.user_uuid).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    user.password_hash = hash_password(new_password)
    db.commit()
    return {"status": True, "message": "Password reset successfully"}


def export_my_data_service(user_info: dict, db: Session):
    user = db.query(User).options(joinedload(User.role)).filter(User.uuid == user_info["uuid"]).first()
    profile = db.query(StudentProfile).filter(StudentProfile.user_uuid == user_info["uuid"]).first()
    return {
        "status": True,
        "message": "Data export ready",
        "export": {
            "user": serialize_user(user),
            "student_profile": None if profile is None else {c.name: getattr(profile, c.name) for c in profile.__table__.columns},
            "shortlist": [
                {"program_id": item.program_id, "note": item.note}
                for item in db.query(Shortlist).filter(Shortlist.user_uuid == user_info["uuid"]).all()
            ],
            "applications": [
                {"id": item.id, "program_id": item.program_id, "status": item.status}
                for item in db.query(Application).filter(Application.user_uuid == user_info["uuid"]).all()
            ],
            "documents": [
                {"id": item.id, "document_type": item.document_type, "file_name": item.file_name, "status": item.status}
                for item in db.query(StudentDocument).filter(StudentDocument.user_uuid == user_info["uuid"]).all()
            ],
            "reviews": [
                {"id": item.id, "university_id": item.university_id, "rating": item.rating, "review_text": item.review_text}
                for item in db.query(Review).filter(Review.author_uuid == user_info["uuid"]).all()
            ],
            "enquiries": [
                {"id": item.id, "university_id": item.university_id, "subject": item.subject, "status": item.status}
                for item in db.query(Enquiry).filter(Enquiry.user_uuid == user_info["uuid"]).all()
            ],
        },
    }


def delete_my_account_service(password: str, user_info: dict, db: Session):
    user = db.query(User).filter(User.uuid == user_info["uuid"]).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    if not verify_password(password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid password")

    from app.services.document_services import delete_user_files

    delete_user_files(user.uuid, db)
    db.query(StudentProfile).filter(StudentProfile.user_uuid == user.uuid).delete()
    db.query(Shortlist).filter(Shortlist.user_uuid == user.uuid).delete()
    db.query(Notification).filter(Notification.user_uuid == user.uuid).delete()
    db.query(NotificationPreference).filter(NotificationPreference.user_uuid == user.uuid).delete()
    db.query(UniversityStaff).filter(UniversityStaff.user_uuid == user.uuid).delete()
    db.query(Review).filter(Review.author_uuid == user.uuid).delete()
    db.query(Enquiry).filter(Enquiry.user_uuid == user.uuid).delete()
    db.query(Application).filter(Application.user_uuid == user.uuid).delete()
    db.delete(user)
    db.commit()
    return {"status": True, "message": "Account deleted successfully"}
