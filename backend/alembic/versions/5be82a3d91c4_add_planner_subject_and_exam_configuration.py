"""Add user-scoped planner subjects, units, topics, and exam links

Revision ID: 5be82a3d91c4
Revises: 4124eceb795a
Create Date: 2026-12-23
"""
from alembic import op
import sqlalchemy as sa


revision = "5be82a3d91c4"
down_revision = "4124eceb795a"
branch_labels = None
depends_on = None


def upgrade() -> None:
    existing_indexes = {index["name"] for index in sa.inspect(op.get_bind()).get_indexes("subjects")}
    for index_name in ("name", "code"):
        if index_name in existing_indexes:
            op.drop_index(index_name, table_name="subjects")

    op.add_column("subjects", sa.Column("user_id", sa.Uuid(), nullable=True))
    op.add_column("subjects", sa.Column("semester", sa.Integer(), nullable=True))
    op.add_column("subjects", sa.Column("credits", sa.Integer(), nullable=True))
    op.add_column("subjects", sa.Column("difficulty_level", sa.String(length=32), nullable=True))
    op.create_foreign_key(
        "fk_subjects_user_id_users",
        "subjects",
        "users",
        ["user_id"],
        ["id"],
    )
    op.create_index("ix_subjects_user_id", "subjects", ["user_id"], unique=False)
    op.create_index("ix_subjects_semester", "subjects", ["semester"], unique=False)
    op.create_unique_constraint(
        "uq_subject_user_semester_name",
        "subjects",
        ["user_id", "semester", "name"],
    )
    op.create_unique_constraint(
        "uq_subject_user_semester_code",
        "subjects",
        ["user_id", "semester", "code"],
    )

    op.create_table(
        "subject_units",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("subject_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["subject_id"], ["subjects.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("subject_id", "name", name="uq_subject_unit_name"),
    )
    op.create_index("ix_subject_units_subject_id", "subject_units", ["subject_id"], unique=False)

    op.add_column("topics", sa.Column("unit_id", sa.Uuid(), nullable=True))
    op.add_column("topics", sa.Column("status", sa.String(length=32), server_default="not_started", nullable=False))
    op.add_column("topics", sa.Column("is_weak_area", sa.Boolean(), server_default=sa.false(), nullable=False))
    op.create_foreign_key(
        "fk_topics_unit_id_subject_units",
        "topics",
        "subject_units",
        ["unit_id"],
        ["id"],
        ondelete="SET NULL",
    )
    op.create_index("ix_topics_unit_id", "topics", ["unit_id"], unique=False)

    op.add_column("exams", sa.Column("calendar_event_id", sa.String(length=36), nullable=True))
    op.create_unique_constraint(
        "uq_exam_user_calendar_event",
        "exams",
        ["user_id", "calendar_event_id"],
    )

    op.create_table(
        "exam_subject_links",
        sa.Column("exam_id", sa.Uuid(), nullable=False),
        sa.Column("subject_id", sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(["exam_id"], ["exams.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["subject_id"], ["subjects.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("exam_id", "subject_id"),
    )
    op.create_table(
        "exam_topic_links",
        sa.Column("exam_id", sa.Uuid(), nullable=False),
        sa.Column("topic_id", sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(["exam_id"], ["exams.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["topic_id"], ["topics.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("exam_id", "topic_id"),
    )


def downgrade() -> None:
    op.drop_table("exam_topic_links")
    op.drop_table("exam_subject_links")
    op.drop_constraint("uq_exam_user_calendar_event", "exams", type_="unique")
    op.drop_column("exams", "calendar_event_id")

    op.drop_index("ix_topics_unit_id", table_name="topics")
    op.drop_constraint("fk_topics_unit_id_subject_units", "topics", type_="foreignkey")
    op.drop_column("topics", "is_weak_area")
    op.drop_column("topics", "status")
    op.drop_column("topics", "unit_id")
    op.drop_index("ix_subject_units_subject_id", table_name="subject_units")
    op.drop_table("subject_units")

    op.drop_constraint("uq_subject_user_semester_code", "subjects", type_="unique")
    op.drop_constraint("uq_subject_user_semester_name", "subjects", type_="unique")
    op.drop_index("ix_subjects_semester", table_name="subjects")
    op.drop_index("ix_subjects_user_id", table_name="subjects")
    op.drop_constraint("fk_subjects_user_id_users", "subjects", type_="foreignkey")
    op.drop_column("subjects", "difficulty_level")
    op.drop_column("subjects", "credits")
    op.drop_column("subjects", "semester")
    op.drop_column("subjects", "user_id")
    op.create_index("name", "subjects", ["name"], unique=True)
    op.create_index("code", "subjects", ["code"], unique=True)
