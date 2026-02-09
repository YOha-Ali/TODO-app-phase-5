"""
Configuration Module for Audit Service

This module loads configuration from environment variables using Pydantic Settings.
"""

import os
from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Service configuration
    service_name: str = "audit"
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

    # Kafka topics
    kafka_topic_task_created: str = "todo.tasks.created"
    kafka_topic_task_updated: str = "todo.tasks.updated"
    kafka_topic_task_completed: str = "todo.tasks.completed"
    kafka_topic_task_deleted: str = "todo.tasks.deleted"

    # Audit configuration
    audit_retention_days: int = 90  # Keep audit logs for 90 days
    enable_audit_log_cleanup: bool = False  # Disable by default for compliance

    # Health check configuration
    health_check_interval: int = 30  # seconds

    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
