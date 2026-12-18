"""Add semester grade cards and course grades

Revision ID: c5f3a2d8e901
Revises: 8162a7720aca
Create Date: 2026-12-18
"""
from alembic import op
import sqlalchemy as sa


revision = "c5f3a2d8e901"
down_revision = "8162a7720aca"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "semester_grade_cards",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("semester", sa.Integer(), nullable=False),
        sa.Column("file_name", sa.String(), nullable=False),
        sa.Column("file_path", sa.String(), nullable=False),
        sa.Column("file_size", sa.Integer(), nullable=True),
        sa.Column("extraction_status", sa.String(), nullable=False),
        sa.Column("extraction_warnings", sa.Text(), nullable=True),
        sa.Column("sgpa", sa.Float(), nullable=True),
        sa.Column("total_credits", sa.Float(), nullable=True),
        sa.Column("verified", sa.Boolean(), nullable=False),
        sa.Column("verified_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "semester", name="uq_grade_card_user_semester"),
    )
    op.create_index(
        "ix_semester_grade_cards_user_id",
        "semester_grade_cards",
        ["user_id"],
        unique=False,
    )

    op.create_table(
        "semester_course_grades",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("grade_card_id", sa.UUID(), nullable=False),
        sa.Column("course_code", sa.String(), nullable=True),
        sa.Column("subject_name", sa.String(), nullable=False),
        sa.Column("credits", sa.Float(), nullable=False),
        sa.Column("awarded_grade", sa.String(), nullable=False),
        sa.Column("grade_point", sa.Float(), nullable=False),
        sa.Column("course_status", sa.String(), nullable=False),
        sa.Column("is_supplementary", sa.Boolean(), nullable=False),
        sa.Column("is_repeated", sa.Boolean(), nullable=False),
        sa.Column("attempt_number", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(
            ["grade_card_id"],
            ["semester_grade_cards.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_semester_course_grades_grade_card_id",
        "semester_course_grades",
        ["grade_card_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_semester_course_grades_grade_card_id",
        table_name="semester_course_grades",
    )
    op.drop_table("semester_course_grades")
    op.drop_index(
        "ix_semester_grade_cards_user_id",
        table_name="semester_grade_cards",
    )
    op.drop_table("semester_grade_cards")
