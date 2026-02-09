"""
Database migration: Extend tasks table with Phase V fields

This migration adds new columns to the existing tasks table:
- due_date: For reminder functionality
- recurring_definition_id: Links task instances to their recurring definition
"""

from alembic import op
import sqlalchemy as sa

# revision identifiers
revision = '002_extend_tasks'
down_revision = '001_recurring_tasks'
branch_labels = None
depends_on = None


def upgrade():
    # Add new columns to existing tasks table
    op.add_column('tasks', sa.Column('due_date', sa.DateTime(), nullable=True))
    op.add_column('tasks', sa.Column('recurring_definition_id', sa.Integer(), nullable=True))

    # Add foreign key constraint
    op.create_foreign_key(
        'fk_tasks_recurring_definition',
        'tasks',
        'recurring_task_definitions',
        ['recurring_definition_id'],
        ['id'],
        ondelete='SET NULL'
    )

    # Create index for recurring tasks
    op.create_index('idx_tasks_recurring_definition_id', 'tasks', ['recurring_definition_id'])


def downgrade():
    op.drop_index('idx_tasks_recurring_definition_id', table_name='tasks')
    op.drop_constraint('fk_tasks_recurring_definition', 'tasks', type_='foreignkey')
    op.drop_column('tasks', 'recurring_definition_id')
    op.drop_column('tasks', 'due_date')
