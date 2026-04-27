from fastapi import HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.models.database_model import User, UserRole
from app.utils.auth_utils import (
    create_access_token,
    ensure_default_roles,
    hash_password,
    serialize_user,
    verify_password,
)


def signup_user_service(request, db: Session, current_user: dict | None = None):
    ensure_default_roles(db)

    existing_user = db.query(User).filter(User.email == request.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="User already exists")

    role = db.query(UserRole).filter(UserRole.id == request.user_role_id).first()
    if role is None:
        raise HTTPException(status_code=400, detail="Invalid user_role_id")

    new_user = User(
        full_name=request.full_name,
        email=request.email,
        password_hash=hash_password(request.password),
        role_id=role.id,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    token = create_access_token(new_user, role.role_name)
    user_data = serialize_user(new_user)

    return {
        "status": True,
        "message": "User registered successfully",
        "access_token": token,
        "token_type": "bearer",
        "current_user": user_data,
        "invited_by": current_user.get("id") if current_user else None,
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

    token = create_access_token(user, user.role.role_name)
    return {
        "status": True,
        "message": "Login successful",
        "access_token": token,
        "token_type": "bearer",
        "current_user": serialize_user(user),
    }


def get_all_users_service(user_info: dict, db: Session, page: int = 1, limit: int = 10, search: str | None = None):
    if user_info.get("role_name") != "university_admin":
        raise HTTPException(status_code=403, detail="Only university_admin can access user list")

    page = max(page, 1)
    limit = min(max(limit, 1), 100)

    query = db.query(User).options(joinedload(User.role))
    if search:
        term = f"%{search.strip()}%"
        query = query.filter(or_(User.full_name.ilike(term), User.email.ilike(term)))

    total = query.count()
    users = query.order_by(User.id.desc()).offset((page - 1) * limit).limit(limit).all()

    return {
        "status": True,
        "message": "Users fetched successfully",
        "page": page,
        "limit": limit,
        "total": total,
        "users": [serialize_user(u) for u in users],
    }


def get_user_details_service(user_id: int, db: Session, user_info: dict):
    user = db.query(User).options(joinedload(User.role)).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    is_owner = user.id == user_info.get("id")
    is_admin = user_info.get("role_name") == "university_admin"
    if not (is_owner or is_admin):
        raise HTTPException(status_code=403, detail="Not allowed to view this user")

    return {
        "status": True,
        "message": "User details fetched successfully",
        "user": serialize_user(user),
    }
