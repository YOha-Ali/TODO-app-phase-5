"""
Database migration: Create recurring_task_definitions table

This migration creates the table for storing recurring task templates
that automatically generate task instances on a schedule.
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers
revision = '001_recurring_tasks'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'recurring_task_definitions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('template_description', sa.String(length=500), nullable=False),
        sa.Column('cron_expression', sa.String(length=100), nullable=False),
        sa.Column('start_date', sa.DateTime(), nullable=False),
        sa.Column('end_date', sa.DateTime(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('NOW()')),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.CheckConstraint('end_date IS NULL OR end_date > start_date', name='check_end_date_after_start')
    )

    # Create indexes for efficient queries
    op.create_index('idx_recurring_task_definitions_user_id', 'recurring_task_definitions', ['user_id'])
    op.create_index('idx_recurring_task_definitions_is_active', 'recurring_task_definitions', ['is_active'])
    op.create_index('idx_recurring_task_definitions_user_active', 'recurring_task_definitions', ['user_id', 'is_active'])


def downgrade():
    op.drop_index('idx_recurring_task_definitions_user_active', table_name='recurring_task_definitions')
    op.drop_index('idx_recurring_task_definitions_is_active', table_name='recurring_task_definitions')
    op.drop_index('idx_recurring_task_definitions_user_id', table_name='recurring_task_definitions')
    op.drop_table('recurring_task_definitions')
