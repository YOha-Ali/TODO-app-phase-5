"""
Event Schemas for Phase V - CloudEvents 1.0 Standard

This module defines Pydantic models for all task and reminder events
following the CloudEvents 1.0 specification.

Reference: https://github.com/cloudevents/spec/blob/v1.0/spec.md
"""

from datetime import datetime
from typing import Any, Dict, Optional
from uuid import uuid4

from pydantic import BaseModel, Field


class CloudEvent(BaseModel):
    """Base CloudEvent 1.0 schema"""

    specversion: str = Field(default="1.0", description="CloudEvents version")
    type: str = Field(..., description="Event type (e.g., com.todo.tasks.created)")
    source: str = Field(..., description="Event source (e.g., todo-backend)")
    id: str = Field(default_factory=lambda: str(uuid4()), description="Unique event ID")
    time: str = Field(
        default_factory=lambda: datetime.utcnow().isoformat() + "Z",
        description="Event timestamp in ISO 8601 format"
    )
    datacontenttype: str = Field(default="application/json", description="Content type of data")
    subject: Optional[str] = Field(None, description="Subject of the event (e.g., tasks/123)")
    data: Dict[str, Any] = Field(..., description="Event payload")

    class Config:
        json_schema_extra = {
            "example": {
                "specversion": "1.0",
                "type": "com.todo.tasks.created",
                "source": "todo-backend",
                "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
                "time": "2026-02-09T10:30:00Z",
                "datacontenttype": "application/json",
                "subject": "tasks/123",
                "data": {
                    "task_id": 123,
                    "user_id": 456,
                    "description": "Buy groceries",
                    "is_complete": False
                }
            }
        }


# Task Event Data Models

class TaskCreatedData(BaseModel):
    """Data payload for task.created event"""

    task_id: int
    user_id: int
    description: str
    is_complete: bool = False
    due_date: Optional[str] = None  # ISO 8601 format
    recurring_definition_id: Optional[int] = None
    created_at: str  # ISO 8601 format


class TaskUpdatedData(BaseModel):
    """Data payload for task.updated event"""

    task_id: int
    user_id: int
    changes: Dict[str, Dict[str, Any]]  # {"field": {"old": value, "new": value}}
    updated_at: str  # ISO 8601 format


class TaskCompletedData(BaseModel):
    """Data payload for task.completed event"""

    task_id: int
    user_id: int
    is_complete: bool = True
    completed_at: str  # ISO 8601 format


class TaskDeletedData(BaseModel):
    """Data payload for task.deleted event"""

    task_id: int
    user_id: int
    deleted_at: str  # ISO 8601 format


# Reminder Event Data Models

class ReminderScheduledData(BaseModel):
    """Data payload for reminder.scheduled event"""

    reminder_id: int
    task_id: int
    user_id: int
    due_date: str  # ISO 8601 format
    reminder_time: str  # ISO 8601 format
    offset: str  # e.g., "1h", "30m"


class ReminderTriggeredData(BaseModel):
    """Data payload for reminder.triggered event"""

    reminder_id: int
    task_id: int
    user_id: int
    task_description: str
    due_date: str  # ISO 8601 format
    reminder_type: str  # "upcoming" or "overdue"


# Event Type Constants

class EventType:
    """Event type constants following CloudEvents naming convention"""

    TASK_CREATED = "com.todo.tasks.created"
    TASK_UPDATED = "com.todo.tasks.updated"
    TASK_COMPLETED = "com.todo.tasks.completed"
    TASK_DELETED = "com.todo.tasks.deleted"
    REMINDER_SCHEDULED = "com.todo.reminders.scheduled"
    REMINDER_TRIGGERED = "com.todo.reminders.triggered"


# Topic Constants

class Topic:
    """Kafka topic names"""

    TASK_CREATED = "todo.tasks.created"
    TASK_UPDATED = "todo.tasks.updated"
    TASK_COMPLETED = "todo.tasks.completed"
    TASK_DELETED = "todo.tasks.deleted"
    REMINDER_SCHEDULED = "todo.reminders.scheduled"
    REMINDER_TRIGGERED = "todo.reminders.triggered"


# Event Builder Functions

def build_task_created_event(
    task_id: int,
    user_id: int,
    description: str,
    is_complete: bool = False,
    due_date: Optional[datetime] = None,
    recurring_definition_id: Optional[int] = None,
    created_at: Optional[datetime] = None
) -> CloudEvent:
    """Build a task.created CloudEvent"""

    created_at = created_at or datetime.utcnow()

    data = TaskCreatedData(
        task_id=task_id,
        user_id=user_id,
        description=description,
        is_complete=is_complete,
        due_date=due_date.isoformat() + "Z" if due_date else None,
        recurring_definition_id=recurring_definition_id,
        created_at=created_at.isoformat() + "Z"
    )

    return CloudEvent(
        type=EventType.TASK_CREATED,
        source="todo-backend",
        subject=f"tasks/{task_id}",
        data=data.model_dump(exclude_none=True)
    )


def build_task_updated_event(
    task_id: int,
    user_id: int,
    changes: Dict[str, Dict[str, Any]],
    updated_at: Optional[datetime] = None
) -> CloudEvent:
    """Build a task.updated CloudEvent"""

    updated_at = updated_at or datetime.utcnow()

    data = TaskUpdatedData(
        task_id=task_id,
        user_id=user_id,
        changes=changes,
        updated_at=updated_at.isoformat() + "Z"
    )

    return CloudEvent(
        type=EventType.TASK_UPDATED,
        source="todo-backend",
        subject=f"tasks/{task_id}",
        data=data.model_dump()
    )


def build_task_completed_event(
    task_id: int,
    user_id: int,
    completed_at: Optional[datetime] = None
) -> CloudEvent:
    """Build a task.completed CloudEvent"""

    completed_at = completed_at or datetime.utcnow()

    data = TaskCompletedData(
        task_id=task_id,
        user_id=user_id,
        completed_at=completed_at.isoformat() + "Z"
    )

    return CloudEvent(
        type=EventType.TASK_COMPLETED,
        source="todo-backend",
        subject=f"tasks/{task_id}",
        data=data.model_dump()
    )


def build_task_deleted_event(
    task_id: int,
    user_id: int,
    deleted_at: Optional[datetime] = None
) -> CloudEvent:
    """Build a task.deleted CloudEvent"""

    deleted_at = deleted_at or datetime.utcnow()

    data = TaskDeletedData(
        task_id=task_id,
        user_id=user_id,
        deleted_at=deleted_at.isoformat() + "Z"
    )

    return CloudEvent(
        type=EventType.TASK_DELETED,
        source="todo-backend",
        subject=f"tasks/{task_id}",
        data=data.model_dump()
    )
