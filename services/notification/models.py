"""
SQLModel Models for Notification Service

This module defines database models for notifications.
"""

from datetime import datetime
from enum import Enum
from typing import Optional

from sqlmodel import Field, SQLModel


class DeliveryStatus(str, Enum):
    """Notification delivery status enum"""
    PENDING = "pending"
    DELIVERED = "delivered"
    FAILED = "failed"
    READ = "read"


class NotificationChannel(str, Enum):
    """Notification delivery channel enum"""
    IN_APP = "in_app"
    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"


class Notification(SQLModel, table=True):
    """
    Notification model.

    This model represents a notification to be delivered to a user.
    """

    __tablename__ = "notifications"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(index=True, description="User to notify")
    task_id: int = Field(index=True, description="Related task ID")
    reminder_id: Optional[int] = Field(default=None, description="Related reminder ID")
    title: str = Field(description="Notification title")
    message: str = Field(description="Notification message")
    channel: NotificationChannel = Field(default=NotificationChannel.IN_APP, description="Delivery channel")
    delivery_status: DeliveryStatus = Field(default=DeliveryStatus.PENDING, index=True, description="Delivery status")
    retry_count: int = Field(default=0, description="Number of delivery attempts")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    delivered_at: Optional[datetime] = Field(default=None, description="Delivery timestamp")
    read_at: Optional[datetime] = Field(default=None, description="Read timestamp")
    error_message: Optional[str] = Field(default=None, description="Error message if delivery failed")

    class Config:
        json_schema_extra = {
            "example": {
                "id": 1,
                "user_id": 456,
                "task_id": 123,
                "reminder_id": 789,
                "title": "Task Reminder",
                "message": "Your task 'Complete project report' is due in 1 hour",
                "channel": "in_app",
                "delivery_status": "delivered",
                "retry_count": 0,
                "created_at": "2026-02-10T17:00:00Z",
                "delivered_at": "2026-02-10T17:00:01Z",
                "read_at": None,
                "error_message": None
            }
        }


class NotificationCreate(SQLModel):
    """Schema for creating a notification"""

    user_id: int
    task_id: int
    reminder_id: Optional[int] = None
    title: str
    message: str
    channel: NotificationChannel = NotificationChannel.IN_APP


class NotificationRead(SQLModel):
    """Schema for reading a notification"""

    id: int
    user_id: int
    task_id: int
    reminder_id: Optional[int]
    title: str
    message: str
    channel: NotificationChannel
    delivery_status: DeliveryStatus
    retry_count: int
    created_at: datetime
    delivered_at: Optional[datetime]
    read_at: Optional[datetime]
    error_message: Optional[str]
