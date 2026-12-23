from sqlalchemy import inspect, text

from database import engine


COLUMN_PATCHES = {
    "user": [
        ("email_verified", "BOOLEAN NOT NULL DEFAULT 0"),
    ],
    "programs": [
        ("subject_area", "VARCHAR(100) NULL"),
        ("campus", "VARCHAR(50) NULL"),
        ("application_route", "VARCHAR(20) NULL"),
        ("ucas_code", "VARCHAR(20) NULL"),
        ("course_url", "VARCHAR(500) NULL"),
        ("fee_year", "VARCHAR(20) NULL"),
        ("last_verified_at", "DATETIME NULL"),
    ],
    "program_requirements": [
        ("min_ielts_component", "DECIMAL(3,1) NULL"),
        ("min_degree_class", "VARCHAR(100) NULL"),
        ("min_ucas_points", "INT NULL"),
        ("accepted_qualifications", "JSON NULL"),
        ("required_subjects", "JSON NULL"),
        ("atas_required", "BOOLEAN NOT NULL DEFAULT 0"),
        ("interview_required", "BOOLEAN NOT NULL DEFAULT 0"),
        ("notes", "TEXT NULL"),
        ("last_verified_at", "DATETIME NULL"),
        ("source_url", "VARCHAR(500) NULL"),
    ],
    "scholarships": [
        ("amount_type", "VARCHAR(20) NULL"),
        ("eligible_fee_status", "VARCHAR(20) NULL"),
        ("eligible_countries", "JSON NULL"),
        ("degree_levels", "JSON NULL"),
        ("opens_at", "DATETIME NULL"),
        ("application_url", "VARCHAR(500) NULL"),
    ],
    "accommodations": [
        ("campus", "VARCHAR(50) NULL"),
        ("price_period", "VARCHAR(20) NULL"),
        ("contract_weeks", "INT NULL"),
    ],
    "reviews": [
        ("author_uuid", "VARCHAR(36) NULL"),
        ("status", "VARCHAR(20) NOT NULL DEFAULT 'approved'"),
        ("is_verified_student", "BOOLEAN NOT NULL DEFAULT 0"),
    ],
}


def upgrade_existing_schema() -> None:
    inspector = inspect(engine)
    existing_tables = set(inspector.get_table_names())
    with engine.begin() as connection:
        for table, columns in COLUMN_PATCHES.items():
            if table not in existing_tables:
                continue
            current = {column["name"] for column in inspector.get_columns(table)}
            added_email_verified = False
            added_review_status = False
            for name, definition in columns:
                if name not in current:
                    connection.execute(text(f"ALTER TABLE {table} ADD COLUMN {name} {definition}"))
                    if table == "user" and name == "email_verified":
                        added_email_verified = True
                    if table == "reviews" and name == "status":
                        added_review_status = True
            if added_email_verified:
                connection.execute(text("UPDATE user SET email_verified = 1"))
            if added_review_status:
                connection.execute(text("UPDATE reviews SET status = 'approved'"))
