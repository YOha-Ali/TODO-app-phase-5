"""
Configuration Module for Reminder Service

This module loads configuration from environment variables using Pydantic Settings.
"""

import os
from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Service configuration
    service_name: str = "reminder"
    environment: str = "development"
    log_level: str = "INFO"

    # Database configuration
    database_url: str = os.getenv(
        "DATABASE_URL",
        "postgresql://todo_user:todo_password@localhost:5432/todo_db"
    )

    # Dapr configuration
    dapr_http_port: int = 3500
    dapr_grpc_port: int = 50001
    dapr_pubsub_name: str = "kafka-pubsub"
    dapr_statestore_name: str = "statestore"

    # Kafka topics
    kafka_topic_task_created: str = "todo.tasks.created"
    kafka_topic_task_updated: str = "todo.tasks.updated"
    kafka_topic_task_completed: str = "todo.tasks.completed"
    kafka_topic_task_deleted: str = "todo.tasks.deleted"
    kafka_topic_reminder_triggered: str = "todo.reminders.triggered"

    # Reminder configuration
    default_reminder_offset_hours: int = 1  # Default: 1 hour before due date
    reminder_check_interval: int = 60  # Check for due reminders every 60 seconds
    reminder_advance_window: int = 300  # Trigger reminders up to 5 minutes early

    # Scheduler configuration (fallback if Dapr Jobs API unavailable)
    use_dapr_jobs: bool = False  # Set to True when Dapr Jobs API is stable
    scheduler_timezone: str = "UTC"
    scheduler_misfire_grace_time: int = 300  # 5 minutes

    # Health check configuration
    health_check_interval: int = 30  # seconds

    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
