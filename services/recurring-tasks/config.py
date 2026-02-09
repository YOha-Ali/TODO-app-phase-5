"""
Configuration Module for Recurring Tasks Service

This module loads configuration from environment variables using Pydantic Settings.
"""

import os
from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Service configuration
    service_name: str = "recurring-tasks"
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

    # Scheduler configuration
    scheduler_timezone: str = "UTC"
    scheduler_misfire_grace_time: int = 300  # 5 minutes
    scheduler_max_instances: int = 1  # Prevent duplicate job execution
    scheduler_coalesce: bool = True  # Combine multiple missed runs into one

    # Task creation configuration
    task_creation_retry_attempts: int = 3
    task_creation_retry_delay: int = 5  # seconds

    # Health check configuration
    health_check_interval: int = 30  # seconds

    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
