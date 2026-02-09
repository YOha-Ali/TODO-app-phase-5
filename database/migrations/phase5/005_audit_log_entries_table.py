"""
Database migration: Create audit_log_entries table

This migration creates the table for storing immutable audit logs
of all task operations.
"""

from alembic import op
import sqlalchemy as sa

# revision identifiers
revision = '005_audit_log_entries'
down_revision = '004_notifications'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'audit_log_entries',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('event_id', sa.String(length=36), nullable=False),
        sa.Column('timestamp', sa.DateTime(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('action_type', sa.String(length=20), nullable=False),
        sa.Column('resource_type', sa.String(length=50), nullable=False, server_default='task'),
        sa.Column('resource_id', sa.Integer(), nullable=False),
        sa.Column('before_state', sa.Text(), nullable=True),
        sa.Column('after_state', sa.Text(), nullable=True),
        sa.Column('ip_address', sa.String(length=45), nullable=True),
        sa.Column('user_agent', sa.String(length=500), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.CheckConstraint("action_type IN ('create', 'read', 'update', 'delete', 'complete')", name='check_action_type'),
        sa.UniqueConstraint('event_id', name='uq_audit_log_entries_event_id')
    )

    # Create indexes for efficient queries
    op.create_index('idx_audit_log_entries_event_id', 'audit_log_entries', ['event_id'])
    op.create_index('idx_audit_log_entries_timestamp', 'audit_log_entries', ['timestamp'])
    op.create_index('idx_audit_log_entries_user_id', 'audit_log_entries', ['user_id'])
    op.create_index('idx_audit_log_entries_action_type', 'audit_log_entries', ['action_type'])
    op.create_index('idx_audit_log_entries_user_timestamp', 'audit_log_entries', ['user_id', 'timestamp'])
    op.create_index('idx_audit_log_entries_resource', 'audit_log_entries', ['resource_type', 'resource_id'])

    # Create trigger function to prevent updates/deletes (immutability)
    op.execute("""
        CREATE OR REPLACE FUNCTION prevent_audit_log_modification()
        RETURNS TRIGGER AS $$
        BEGIN
            RAISE EXCEPTION 'Audit log entries are immutable and cannot be modified or deleted';
        END;
        $$ LANGUAGE plpgsql;
    """)

    # Create triggers
    op.execute("""
        CREATE TRIGGER trigger_prevent_audit_log_update
        BEFORE UPDATE ON audit_log_entries
        FOR EACH ROW EXECUTE FUNCTION prevent_audit_log_modification();
    """)

    op.execute("""
        CREATE TRIGGER trigger_prevent_audit_log_delete
        BEFORE DELETE ON audit_log_entries
        FOR EACH ROW EXECUTE FUNCTION prevent_audit_log_modification();
    """)


def downgrade():
    op.execute('DROP TRIGGER IF EXISTS trigger_prevent_audit_log_delete ON audit_log_entries')
    op.execute('DROP TRIGGER IF EXISTS trigger_prevent_audit_log_update ON audit_log_entries')
    op.execute('DROP FUNCTION IF EXISTS prevent_audit_log_modification()')

    op.drop_index('idx_audit_log_entries_resource', table_name='audit_log_entries')
    op.drop_index('idx_audit_log_entries_user_timestamp', table_name='audit_log_entries')
    op.drop_index('idx_audit_log_entries_action_type', table_name='audit_log_entries')
    op.drop_index('idx_audit_log_entries_user_id', table_name='audit_log_entries')
    op.drop_index('idx_audit_log_entries_timestamp', table_name='audit_log_entries')
    op.drop_index('idx_audit_log_entries_event_id', table_name='audit_log_entries')
    op.drop_table('audit_log_entries')
