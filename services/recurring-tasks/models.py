"""
SQLModel Models for Recurring Tasks Service

This module defines database models for recurring task definitions.
"""

from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class RecurringTaskDefinition(SQLModel, table=True):
    """
    Recurring task definition model.

    This model represents a recurring task schedule that automatically
    creates task instances based on a cron expression.
    """

    __tablename__ = "recurring_task_definitions"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(index=True, description="User who owns this recurring task")
    description: str = Field(description="Task description template")
    cron_expression: str = Field(description="Cron expression for scheduling (e.g., '0 9 * * *')")
    is_active: bool = Field(default=True, index=True, description="Whether this recurring task is active")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")
    last_run_at: Optional[datetime] = Field(default=None, description="Last execution timestamp")
    next_run_at: Optional[datetime] = Field(default=None, description="Next scheduled execution")

    class Config:
        json_schema_extra = {
            "example": {
                "id": 1,
                "user_id": 123,
                "description": "Daily standup meeting",
                "cron_expression": "0 9 * * 1-5",
                "is_active": True,
                "created_at": "2026-02-09T10:00:00Z",
                "updated_at": "2026-02-09T10:00:00Z",
                "last_run_at": "2026-02-09T09:00:00Z",
                "next_run_at": "2026-02-10T09:00:00Z"
            }
        }


class RecurringTaskDefinitionCreate(SQLModel):
    """Schema for creating a recurring task definition"""

    user_id: int
    description: str
    cron_expression: str
    is_active: bool = True


class RecurringTaskDefinitionUpdate(SQLModel):
    """Schema for updating a recurring task definition"""

    description: Optional[str] = None
    cron_expression: Optional[str] = None
    is_active: Optional[bool] = None


class RecurringTaskDefinitionRead(SQLModel):
    """Schema for reading a recurring task definition"""

    id: int
    user_id: int
    description: str
    cron_expression: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    last_run_at: Optional[datetime]
    next_run_at: Optional[datetime]


class TaskInstance(SQLModel):
    """
    Schema for task instance to be created.

    This is not a database model - it represents the data structure
    for creating a task via Dapr service invocation.
    """

    user_id: int
    description: str
    is_complete: bool = False
    due_date: Optional[str] = None  # ISO 8601 format
    recurring_definition_id: Optional[int] = None

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": 123,
                "description": "Daily standup meeting",
                "is_complete": False,
                "due_date": "2026-02-10T09:00:00Z",
                "recurring_definition_id": 1
            }
        }
