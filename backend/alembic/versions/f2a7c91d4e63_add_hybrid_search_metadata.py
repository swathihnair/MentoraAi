"""Add file metadata used by hybrid Study Hub search.

Revision ID: f2a7c91d4e63
Revises: 81d7c2f3b6a1
"""
from alembic import op
import sqlalchemy as sa


revision = "f2a7c91d4e63"
down_revision = "81d7c2f3b6a1"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("learning_resources", sa.Column("content_hash", sa.String(64), nullable=True))
    op.add_column("learning_resources", sa.Column("file_modified_at", sa.DateTime(), nullable=True))
    op.add_column(
        "learning_resources",
        sa.Column("access_count", sa.Integer(), server_default="0", nullable=False),
    )
    op.add_column("learning_resources", sa.Column("last_accessed_at", sa.DateTime(), nullable=True))


def downgrade() -> None:
    op.drop_column("learning_resources", "last_accessed_at")
    op.drop_column("learning_resources", "access_count")
    op.drop_column("learning_resources", "file_modified_at")
    op.drop_column("learning_resources", "content_hash")
