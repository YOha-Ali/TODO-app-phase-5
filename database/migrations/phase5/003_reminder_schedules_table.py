"""
Database migration: Create reminder_schedules table

This migration creates the table for storing reminder schedules
for tasks with due dates.
"""

from alembic import op
import sqlalchemy as sa

# revision identifiers
revision = '003_reminder_schedules'
down_revision = '002_extend_tasks'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'reminder_schedules',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('task_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('due_date', sa.DateTime(), nullable=False),
        sa.Column('reminder_offsets', sa.String(length=200), nullable=False),
        sa.Column('status', sa.String(length=20), nullable=False, server_default='pending'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('NOW()')),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['task_id'], ['tasks.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.CheckConstraint("status IN ('pending', 'sent', 'failed', 'cancelled')", name='check_status')
    )

    # Create indexes for efficient queries
    op.create_index('idx_reminder_schedules_task_id', 'reminder_schedules', ['task_id'])
    op.create_index('idx_reminder_schedules_user_id', 'reminder_schedules', ['user_id'])
    op.create_index('idx_reminder_schedules_status', 'reminder_schedules', ['status'])
    op.create_index('idx_reminder_schedules_status_due_date', 'reminder_schedules', ['status', 'due_date'])


def downgrade():
    op.drop_index('idx_reminder_schedules_status_due_date', table_name='reminder_schedules')
    op.drop_index('idx_reminder_schedules_status', table_name='reminder_schedules')
    op.drop_index('idx_reminder_schedules_user_id', table_name='reminder_schedules')
    op.drop_index('idx_reminder_schedules_task_id', table_name='reminder_schedules')
    op.drop_table('reminder_schedules')
