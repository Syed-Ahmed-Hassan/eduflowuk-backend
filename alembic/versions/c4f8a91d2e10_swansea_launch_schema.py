"""swansea launch schema

Revision ID: c4f8a91d2e10
Revises: 2c1a5208b0b8
Create Date: 2026-12-23 16:40:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c4f8a91d2e10"
down_revision: Union[str, Sequence[str], None] = "2c1a5208b0b8"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("user", sa.Column("email_verified", sa.Boolean(), nullable=False, server_default=sa.false()))
    op.execute("UPDATE user SET email_verified = 1")

    for column in [
        sa.Column("subject_area", sa.String(length=100), nullable=True),
        sa.Column("campus", sa.String(length=50), nullable=True),
        sa.Column("application_route", sa.String(length=20), nullable=True),
        sa.Column("ucas_code", sa.String(length=20), nullable=True),
        sa.Column("course_url", sa.String(length=500), nullable=True),
        sa.Column("fee_year", sa.String(length=20), nullable=True),
        sa.Column("last_verified_at", sa.DateTime(), nullable=True),
    ]:
        op.add_column("programs", column)

    for column in [
        sa.Column("min_ielts_component", sa.Numeric(3, 1), nullable=True),
        sa.Column("min_degree_class", sa.String(length=100), nullable=True),
        sa.Column("min_ucas_points", sa.Integer(), nullable=True),
        sa.Column("accepted_qualifications", sa.JSON(), nullable=True),
        sa.Column("required_subjects", sa.JSON(), nullable=True),
        sa.Column("atas_required", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("interview_required", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("last_verified_at", sa.DateTime(), nullable=True),
        sa.Column("source_url", sa.String(length=500), nullable=True),
    ]:
        op.add_column("program_requirements", column)

    for column in [
        sa.Column("amount_type", sa.String(length=20), nullable=True),
        sa.Column("eligible_fee_status", sa.String(length=20), nullable=True),
        sa.Column("eligible_countries", sa.JSON(), nullable=True),
        sa.Column("degree_levels", sa.JSON(), nullable=True),
        sa.Column("opens_at", sa.DateTime(), nullable=True),
        sa.Column("application_url", sa.String(length=500), nullable=True),
    ]:
        op.add_column("scholarships", column)

    op.add_column("accommodations", sa.Column("campus", sa.String(length=50), nullable=True))
    op.add_column("accommodations", sa.Column("price_period", sa.String(length=20), nullable=True))
    op.add_column("accommodations", sa.Column("contract_weeks", sa.Integer(), nullable=True))

    op.add_column("reviews", sa.Column("author_uuid", sa.String(length=36), nullable=True))
    op.add_column("reviews", sa.Column("status", sa.String(length=20), nullable=False, server_default="approved"))
    op.add_column("reviews", sa.Column("is_verified_student", sa.Boolean(), nullable=False, server_default=sa.false()))


def downgrade() -> None:
    op.drop_column("reviews", "is_verified_student")
    op.drop_column("reviews", "status")
    op.drop_column("reviews", "author_uuid")
    op.drop_column("accommodations", "contract_weeks")
    op.drop_column("accommodations", "price_period")
    op.drop_column("accommodations", "campus")
    for name in ["application_url", "opens_at", "degree_levels", "eligible_countries", "eligible_fee_status", "amount_type"]:
        op.drop_column("scholarships", name)
    for name in ["source_url", "last_verified_at", "notes", "interview_required", "atas_required", "required_subjects", "accepted_qualifications", "min_ucas_points", "min_degree_class", "min_ielts_component"]:
        op.drop_column("program_requirements", name)
    for name in ["last_verified_at", "fee_year", "course_url", "ucas_code", "application_route", "campus", "subject_area"]:
        op.drop_column("programs", name)
    op.drop_column("user", "email_verified")
