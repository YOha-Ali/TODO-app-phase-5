"""
SQLModel Models for Audit Service

This module defines database models for audit log entries.
"""

from datetime import datetime
from typing import Optional, Dict, Any

from sqlmodel import Field, SQLModel, Column, JSON


class AuditLogEntry(SQLModel, table=True):
    """
    Audit log entry model.

    This model represents an immutable audit log entry for task operations.
    Once created, entries cannot be modified or deleted (enforced by database triggers).
    """

    __tablename__ = "audit_log_entries"

    id: Optional[int] = Field(default=None, primary_key=True)
    event_id: str = Field(unique=True, index=True, description="CloudEvent ID (for idempotency)")
    event_type: str = Field(index=True, description="Event type (e.g., com.todo.tasks.created)")
    event_source: str = Field(description="Event source (e.g., todo-backend)")
    event_time: datetime = Field(index=True, description="Event timestamp")

    # Task information
    task_id: int = Field(index=True, description="Task ID")
    user_id: int = Field(index=True, description="User who performed the action")

    # Action details
    action: str = Field(index=True, description="Action performed (created/updated/completed/deleted)")

    # Event data (stored as JSON)
    event_data: Dict[str, Any] = Field(sa_column=Column(JSON), description="Full event data")

    # Metadata
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True, description="Audit log creation timestamp")
    ip_address: Optional[str] = Field(default=None, description="IP address of the user (if available)")
    user_agent: Optional[str] = Field(default=None, description="User agent (if available)")

    class Config:
        json_schema_extra = {
            "example": {
                "id": 1,
                "event_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
                "event_type": "com.todo.tasks.created",
                "event_source": "todo-backend",
                "event_time": "2026-02-09T10:30:00Z",
                "task_id": 123,
                "user_id": 456,
                "action": "created",
                "event_data": {
                    "task_id": 123,
                    "user_id": 456,
                    "description": "Buy groceries",
                    "is_complete": False
                },
                "created_at": "2026-02-09T10:30:01Z",
                "ip_address": "192.168.1.100",
                "user_agent": "Mozilla/5.0..."
            }
        }


class AuditLogEntryRead(SQLModel):
    """Schema for reading an audit log entry"""

    id: int
    event_id: str
    event_type: str
    event_source: str
    event_time: datetime
    task_id: int
    user_id: int
    action: str
    event_data: Dict[str, Any]
    created_at: datetime
    ip_address: Optional[str]
    user_agent: Optional[str]


class AuditLogStats(SQLModel):
    """Schema for audit log statistics"""

    total_entries: int
    entries_by_action: Dict[str, int]
    entries_by_user: Dict[int, int]
    oldest_entry: Optional[datetime]
    newest_entry: Optional[datetime]
