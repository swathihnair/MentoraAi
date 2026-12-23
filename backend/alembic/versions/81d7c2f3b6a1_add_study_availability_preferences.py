"""Add per-user study availability preferences

Revision ID: 81d7c2f3b6a1
Revises: 5be82a3d91c4
Create Date: 2026-12-24
"""
from alembic import op
import sqlalchemy as sa


revision = "81d7c2f3b6a1"
down_revision = "5be82a3d91c4"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "study_availability_preferences",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("weekly_availability", sa.JSON(), nullable=False),
        sa.Column("recurring_unavailable_periods", sa.JSON(), nullable=False),
        sa.Column("max_daily_study_minutes", sa.Integer(), nullable=False),
        sa.Column("preferred_min_session_minutes", sa.Integer(), nullable=False),
        sa.Column("preferred_max_session_minutes", sa.Integer(), nullable=False),
        sa.Column("break_duration_minutes", sa.Integer(), nullable=False),
        sa.Column("max_continuous_study_minutes", sa.Integer(), nullable=False),
        sa.Column("preferred_study_periods", sa.JSON(), nullable=False),
        sa.Column("revision_days_before_exam", sa.Integer(), nullable=False),
        sa.Column("reserve_day_before_exam", sa.Boolean(), nullable=False),
        sa.Column("revision_sessions_per_topic", sa.Integer(), nullable=True),
        sa.Column("buffer_between_major_sessions", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", name="uq_study_availability_preferences_user_id"),
    )


def downgrade() -> None:
    op.drop_table("study_availability_preferences")
