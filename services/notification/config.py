"""
Configuration Module for Notification Service

This module loads configuration from environment variables using Pydantic Settings.
"""

import os
from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Service configuration
    service_name: str = "notification"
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
    kafka_topic_reminder_triggered: str = "todo.reminders.triggered"

    # Notification configuration
    notification_channels: list = ["in_app"]  # Future: email, sms, push
    notification_retry_attempts: int = 3
    notification_retry_delay: int = 5  # seconds

    # Health check configuration
    health_check_interval: int = 30  # seconds

    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
