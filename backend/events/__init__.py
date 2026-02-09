"""
Event Publishing Module for Phase V

This module provides event publishing capabilities for the Todo application,
enabling event-driven architecture with Kafka/Redpanda Cloud via Dapr.

Components:
- schemas: CloudEvent schemas and builder functions
- publisher: Dapr pubsub client wrapper
- hooks: Integration hooks for existing backend endpoints

Usage:
    # Import hook functions for integration
    from backend.events.hooks import (
        publish_task_created_event,
        publish_task_updated_event,
        publish_task_completed_event,
        publish_task_deleted_event
    )

    # Use in FastAPI endpoints with BackgroundTasks
    @app.post("/tasks")
    async def create_task(task: Task, background_tasks: BackgroundTasks):
        saved_task = db.save(task)
        background_tasks.add_task(
            publish_task_created_event,
            task_id=saved_task.id,
            user_id=saved_task.user_id,
            description=saved_task.description
        )
        return saved_task

For detailed integration instructions, see INTEGRATION.md
"""

from .hooks import (
    compute_task_changes,
    publish_task_completed_event,
    publish_task_created_event,
    publish_task_deleted_event,
    publish_task_updated_event,
)
from .publisher import EventPublisher, get_event_publisher
from .schemas import (
    CloudEvent,
    EventType,
    Topic,
    build_task_completed_event,
    build_task_created_event,
    build_task_deleted_event,
    build_task_updated_event,
)

__all__ = [
    # Hook functions (primary integration points)
    "publish_task_created_event",
    "publish_task_updated_event",
    "publish_task_completed_event",
    "publish_task_deleted_event",
    "compute_task_changes",
    # Publisher
    "EventPublisher",
    "get_event_publisher",
    # Schemas
    "CloudEvent",
    "EventType",
    "Topic",
    "build_task_created_event",
    "build_task_updated_event",
    "build_task_completed_event",
    "build_task_deleted_event",
]

__version__ = "1.0.0"
