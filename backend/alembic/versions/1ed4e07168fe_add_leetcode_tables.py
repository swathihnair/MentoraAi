"""add_leetcode_tables

Revision ID: 1ed4e07168fe
Revises: c5f3a2d8e901
Create Date: 2026-12-20 11:49:51.140274

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '1ed4e07168fe'
down_revision = 'c5f3a2d8e901'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # LeetCode Profile
    op.create_table(
        'leetcode_profiles',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id'), nullable=False, unique=True),
        sa.Column('leetcode_username', sa.String(255), nullable=False, unique=True, index=True),
        sa.Column('profile_url', sa.String(255)),
        sa.Column('real_name', sa.String(255)),
        sa.Column('avatar_url', sa.String(255)),
        sa.Column('ranking', sa.Integer),
        sa.Column('reputation', sa.Integer),
        sa.Column('is_connected', sa.Boolean, default=True),
        sa.Column('sync_status', sa.String(255), default='pending'),
        sa.Column('last_synced_at', sa.DateTime),
        sa.Column('connected_at', sa.DateTime),
        sa.Column('created_at', sa.DateTime),
        sa.Column('updated_at', sa.DateTime),
    )
    
    # LeetCode Statistics
    op.create_table(
        'leetcode_statistics',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id'), nullable=False, index=True),
        sa.Column('total_solved', sa.Integer, default=0),
        sa.Column('easy_solved', sa.Integer, default=0),
        sa.Column('medium_solved', sa.Integer, default=0),
        sa.Column('hard_solved', sa.Integer, default=0),
        sa.Column('total_questions', sa.Integer),
        sa.Column('easy_total', sa.Integer),
        sa.Column('medium_total', sa.Integer),
        sa.Column('hard_total', sa.Integer),
        sa.Column('acceptance_rate', sa.Float),
        sa.Column('contest_rating', sa.Float),
        sa.Column('contest_ranking', sa.Integer),
        sa.Column('contests_attended', sa.Integer, default=0),
        sa.Column('submission_count', sa.Integer, default=0),
        sa.Column('updated_at', sa.DateTime),
    )
    
    # LeetCode Topic Stats
    op.create_table(
        'leetcode_topic_stats',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id'), nullable=False, index=True),
        sa.Column('topic_name', sa.String(255), nullable=False, index=True),
        sa.Column('solved_count', sa.Integer, default=0),
        sa.Column('easy_count', sa.Integer, default=0),
        sa.Column('medium_count', sa.Integer, default=0),
        sa.Column('hard_count', sa.Integer, default=0),
        sa.Column('difficulty_breakdown', sa.JSON),
        sa.Column('assessment_status', sa.String(255)),
        sa.Column('assessment_reason', sa.Text),
        sa.Column('last_activity', sa.DateTime),
        sa.Column('updated_at', sa.DateTime),
    )
    
    # LeetCode Submissions
    op.create_table(
        'leetcode_submissions',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id'), nullable=False, index=True),
        sa.Column('submission_id', sa.String(255), index=True),
        sa.Column('problem_id', sa.String(255), nullable=False),
        sa.Column('problem_title', sa.String(255), nullable=False),
        sa.Column('problem_slug', sa.String(255)),
        sa.Column('difficulty', sa.String(255)),
        sa.Column('topics', sa.JSON),
        sa.Column('submission_status', sa.String(255)),
        sa.Column('language', sa.String(255)),
        sa.Column('runtime_ms', sa.Integer),
        sa.Column('memory_mb', sa.Float),
        sa.Column('submitted_at', sa.DateTime),
        sa.Column('created_at', sa.DateTime),
    )
    
    # LeetCode Assessments
    op.create_table(
        'leetcode_assessments',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id'), nullable=False, index=True),
        sa.Column('overall_summary', sa.Text),
        sa.Column('coding_level', sa.String(255)),
        sa.Column('placement_readiness', sa.String(255)),
        sa.Column('strengths', sa.JSON),
        sa.Column('weaknesses', sa.JSON),
        sa.Column('recommendations', sa.JSON),
        sa.Column('consistency_score', sa.Float),
        sa.Column('difficulty_balance_score', sa.Float),
        sa.Column('topic_coverage_score', sa.Float),
        sa.Column('created_at', sa.DateTime),
    )
    
    # LeetCode Roadmaps
    op.create_table(
        'leetcode_roadmaps',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id'), nullable=False, index=True),
        sa.Column('title', sa.String(255)),
        sa.Column('roadmap_data', sa.JSON),
        sa.Column('progress_data', sa.JSON),
        sa.Column('total_problems', sa.Integer, default=0),
        sa.Column('completed_problems', sa.Integer, default=0),
        sa.Column('target_weeks', sa.Integer),
        sa.Column('current_week', sa.Integer, default=1),
        sa.Column('is_active', sa.Boolean, default=True),
        sa.Column('created_at', sa.DateTime),
        sa.Column('updated_at', sa.DateTime),
    )


def downgrade() -> None:
    op.drop_table('leetcode_roadmaps')
    op.drop_table('leetcode_assessments')
    op.drop_table('leetcode_submissions')
    op.drop_table('leetcode_topic_stats')
    op.drop_table('leetcode_statistics')
    op.drop_table('leetcode_profiles')
