"""add_career_readiness_tables

Revision ID: 4124eceb795a
Revises: 1ed4e07168fe
Create Date: 2026-12-20 21:16:55.949101

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '4124eceb795a'
down_revision = '1ed4e07168fe'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create career_readiness_profiles table
    op.create_table(
        'career_readiness_profiles',
        sa.Column('id', sa.String(36), nullable=False),
        sa.Column('user_id', sa.String(36), nullable=False),
        sa.Column('dream_role', sa.String(255), nullable=False, server_default='software-engineer'),
        sa.Column('overall_readiness_score', sa.Float(), server_default='0.0'),
        sa.Column('leetcode_readiness_score', sa.Float(), server_default='0.0'),
        sa.Column('github_readiness_score', sa.Float(), server_default='0.0'),
        sa.Column('readiness_level', sa.String(255)),
        sa.Column('last_analyzed_at', sa.DateTime()),
        sa.Column('analysis_count', sa.Integer(), server_default='0'),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.func.now(), onupdate=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.UniqueConstraint('user_id')
    )
    op.create_index('ix_career_readiness_profiles_user_id', 'career_readiness_profiles', ['user_id'])
    
    # Create github_analyses table
    op.create_table(
        'github_analyses',
        sa.Column('id', sa.String(36), nullable=False),
        sa.Column('user_id', sa.String(36), nullable=False),
        sa.Column('github_username', sa.String(255), nullable=False),
        sa.Column('github_id', sa.Integer()),
        sa.Column('profile_url', sa.String(255)),
        sa.Column('avatar_url', sa.String(255)),
        sa.Column('public_repos', sa.Integer(), server_default='0'),
        sa.Column('total_stars', sa.Integer(), server_default='0'),
        sa.Column('followers', sa.Integer(), server_default='0'),
        sa.Column('following', sa.Integer(), server_default='0'),
        sa.Column('active_repos', sa.Integer(), server_default='0'),
        sa.Column('forked_repos', sa.Integer(), server_default='0'),
        sa.Column('original_repos', sa.Integer(), server_default='0'),
        sa.Column('language_distribution', sa.JSON()),
        sa.Column('primary_language', sa.String(255)),
        sa.Column('total_languages', sa.Integer(), server_default='0'),
        sa.Column('total_commits', sa.Integer(), server_default='0'),
        sa.Column('commits_last_year', sa.Integer(), server_default='0'),
        sa.Column('contribution_streak', sa.Integer(), server_default='0'),
        sa.Column('avg_commits_per_week', sa.Float(), server_default='0.0'),
        sa.Column('repos_with_readme', sa.Integer(), server_default='0'),
        sa.Column('repos_with_description', sa.Integer(), server_default='0'),
        sa.Column('repos_with_topics', sa.Integer(), server_default='0'),
        sa.Column('documentation_score', sa.Float(), server_default='0.0'),
        sa.Column('last_commit_date', sa.DateTime()),
        sa.Column('account_age_days', sa.Integer()),
        sa.Column('is_active', sa.Boolean(), server_default='1'),
        sa.Column('top_repositories', sa.JSON()),
        sa.Column('sync_status', sa.String(255), server_default='pending'),
        sa.Column('sync_error', sa.Text()),
        sa.Column('last_synced_at', sa.DateTime()),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.func.now(), onupdate=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE')
    )
    op.create_index('ix_github_analyses_user_id', 'github_analyses', ['user_id'])
    op.create_index('ix_github_analyses_github_username', 'github_analyses', ['github_username'])
    
    # Create role_requirements table
    op.create_table(
        'role_requirements',
        sa.Column('id', sa.String(36), nullable=False),
        sa.Column('role_name', sa.String(255), nullable=False),
        sa.Column('role_display_name', sa.String(255), nullable=False),
        sa.Column('role_description', sa.Text()),
        sa.Column('required_languages', sa.JSON()),
        sa.Column('preferred_languages', sa.JSON()),
        sa.Column('required_dsa_topics', sa.JSON()),
        sa.Column('preferred_dsa_topics', sa.JSON()),
        sa.Column('min_repositories', sa.Integer(), server_default='5'),
        sa.Column('min_commits', sa.Integer(), server_default='50'),
        sa.Column('min_documentation_score', sa.Float(), server_default='50.0'),
        sa.Column('min_problems_solved', sa.Integer(), server_default='100'),
        sa.Column('min_medium_problems', sa.Integer(), server_default='30'),
        sa.Column('min_hard_problems', sa.Integer(), server_default='5'),
        sa.Column('leetcode_weight', sa.Float(), server_default='0.5'),
        sa.Column('github_weight', sa.Float(), server_default='0.5'),
        sa.Column('scoring_criteria', sa.JSON()),
        sa.Column('is_active', sa.Boolean(), server_default='1'),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.func.now(), onupdate=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('role_name')
    )
    op.create_index('ix_role_requirements_role_name', 'role_requirements', ['role_name'])
    
    # Create improvement_roadmaps table
    op.create_table(
        'improvement_roadmaps',
        sa.Column('id', sa.String(36), nullable=False),
        sa.Column('user_id', sa.String(36), nullable=False),
        sa.Column('target_role', sa.String(255), nullable=False),
        sa.Column('current_readiness_score', sa.Float(), server_default='0.0'),
        sa.Column('target_readiness_score', sa.Float(), server_default='80.0'),
        sa.Column('skill_gaps', sa.JSON()),
        sa.Column('strength_areas', sa.JSON()),
        sa.Column('missing_languages', sa.JSON()),
        sa.Column('weak_languages', sa.JSON()),
        sa.Column('weak_dsa_topics', sa.JSON()),
        sa.Column('missing_dsa_topics', sa.JSON()),
        sa.Column('github_recommendations', sa.JSON()),
        sa.Column('immediate_actions', sa.JSON()),
        sa.Column('short_term_actions', sa.JSON()),
        sa.Column('long_term_actions', sa.JSON()),
        sa.Column('estimated_weeks', sa.Integer()),
        sa.Column('weekly_hours_required', sa.Float()),
        sa.Column('overall_summary', sa.Text()),
        sa.Column('next_steps', sa.Text()),
        sa.Column('progress_data', sa.JSON()),
        sa.Column('is_active', sa.Boolean(), server_default='1'),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.func.now(), onupdate=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE')
    )
    op.create_index('ix_improvement_roadmaps_user_id', 'improvement_roadmaps', ['user_id'])
    
    # Create career_readiness_history table
    op.create_table(
        'career_readiness_history',
        sa.Column('id', sa.String(36), nullable=False),
        sa.Column('user_id', sa.String(36), nullable=False),
        sa.Column('dream_role', sa.String(255), nullable=False),
        sa.Column('overall_readiness_score', sa.Float(), server_default='0.0'),
        sa.Column('leetcode_readiness_score', sa.Float(), server_default='0.0'),
        sa.Column('github_readiness_score', sa.Float(), server_default='0.0'),
        sa.Column('leetcode_problems_solved', sa.Integer(), server_default='0'),
        sa.Column('github_repos_count', sa.Integer(), server_default='0'),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE')
    )
    op.create_index('ix_career_readiness_history_user_id', 'career_readiness_history', ['user_id'])


def downgrade() -> None:
    op.drop_index('ix_career_readiness_history_user_id', 'career_readiness_history')
    op.drop_table('career_readiness_history')
    
    op.drop_index('ix_improvement_roadmaps_user_id', 'improvement_roadmaps')
    op.drop_table('improvement_roadmaps')
    
    op.drop_index('ix_role_requirements_role_name', 'role_requirements')
    op.drop_table('role_requirements')
    
    op.drop_index('ix_github_analyses_github_username', 'github_analyses')
    op.drop_index('ix_github_analyses_user_id', 'github_analyses')
    op.drop_table('github_analyses')
    
    op.drop_index('ix_career_readiness_profiles_user_id', 'career_readiness_profiles')
    op.drop_table('career_readiness_profiles')
