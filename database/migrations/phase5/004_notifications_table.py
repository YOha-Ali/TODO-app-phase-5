"""
Database migration: Create notifications table

This migration creates the table for storing notifications
to be delivered to users.
"""

from alembic import op
import sqlalchemy as sa

# revision identifiers
revision = '004_notifications'
down_revision = '003_reminder_schedules'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'notifications',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('notification_type', sa.String(length=20), nullable=False),
        sa.Column('task_id', sa.Integer(), nullable=True),
        sa.Column('message', sa.String(length=1000), nullable=False),
        sa.Column('delivery_status', sa.String(length=20), nullable=False, server_default='pending'),
        sa.Column('delivered_at', sa.DateTime(), nullable=True),
        sa.Column('read_at', sa.DateTime(), nullable=True),
        sa.Column('retry_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('NOW()')),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['task_id'], ['tasks.id'], ondelete='SET NULL'),
        sa.CheckConstraint("notification_type IN ('reminder', 'overdue', 'system')", name='check_notification_type'),
        sa.CheckConstraint("delivery_status IN ('pending', 'sent', 'failed', 'read')", name='check_delivery_status'),
        sa.CheckConstraint('retry_count >= 0', name='check_retry_count')
    )

    # Create indexes for efficient queries
    op.create_index('idx_notifications_user_id', 'notifications', ['user_id'])
    op.create_index('idx_notifications_delivery_status', 'notifications', ['delivery_status'])
    op.create_index('idx_notifications_created_at', 'notifications', ['created_at'])
    op.create_index('idx_notifications_user_status', 'notifications', ['user_id', 'delivery_status'])


def downgrade():
    op.drop_index('idx_notifications_user_status', table_name='notifications')
    op.drop_index('idx_notifications_created_at', table_name='notifications')
    op.drop_index('idx_notifications_delivery_status', table_name='notifications')
    op.drop_index('idx_notifications_user_id', table_name='notifications')
    op.drop_table('notifications')
