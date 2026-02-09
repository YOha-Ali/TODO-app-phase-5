"""
SQLModel Models for Reminder Service

This module defines database models for reminder schedules.
"""

from datetime import datetime
from enum import Enum
from typing import Optional

from sqlmodel import Field, SQLModel


class ReminderStatus(str, Enum):
    """Reminder status enum"""
    SCHEDULED = "scheduled"
    TRIGGERED = "triggered"
    CANCELLED = "cancelled"


class ReminderSchedule(SQLModel, table=True):
    """
    Reminder schedule model.

    This model represents a scheduled reminder for a task with a due date.
    """

    __tablename__ = "reminder_schedules"

    id: Optional[int] = Field(default=None, primary_key=True)
    task_id: int = Field(index=True, description="Task ID this reminder is for")
    user_id: int = Field(index=True, description="User who owns this task")
    due_date: datetime = Field(description="Task due date")
    reminder_time: datetime = Field(index=True, description="When to trigger the reminder")
    offset_minutes: int = Field(description="Minutes before due date to remind (e.g., 60 for 1 hour)")
    status: ReminderStatus = Field(default=ReminderStatus.SCHEDULED, index=True, description="Reminder status")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    triggered_at: Optional[datetime] = Field(default=None, description="When reminder was triggered")

    class Config:
        json_schema_extra = {
            "example": {
                "id": 1,
                "task_id": 123,
                "user_id": 456,
                "due_date": "2026-02-10T18:00:00Z",
                "reminder_time": "2026-02-10T17:00:00Z",
                "offset_minutes": 60,
                "status": "scheduled",
                "created_at": "2026-02-09T10:00:00Z",
                "triggered_at": None
            }
        }


class ReminderScheduleCreate(SQLModel):
    """Schema for creating a reminder schedule"""

    task_id: int
    user_id: int
    due_date: datetime
    offset_minutes: int = 60  # Default: 1 hour before


class ReminderScheduleRead(SQLModel):
    """Schema for reading a reminder schedule"""

    id: int
    task_id: int
    user_id: int
    due_date: datetime
    reminder_time: datetime
    offset_minutes: int
    status: ReminderStatus
    created_at: datetime
    triggered_at: Optional[datetime]


class ReminderTriggeredEvent(SQLModel):
    """
    Schema for reminder.triggered event data.

    This is published to Kafka when a reminder is triggered.
    """

    reminder_id: int
    task_id: int
    user_id: int
    task_description: str
    due_date: str  # ISO 8601 format
    reminder_type: str  # "upcoming" or "overdue"

    class Config:
        json_schema_extra = {
            "example": {
                "reminder_id": 1,
                "task_id": 123,
                "user_id": 456,
                "task_description": "Complete project report",
                "due_date": "2026-02-10T18:00:00Z",
                "reminder_type": "upcoming"
            }
        }
