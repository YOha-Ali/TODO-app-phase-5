"""
Event Hooks for Task Operations

This module provides hook functions that can be integrated into the existing
backend to publish events when tasks are created, updated, completed, or deleted.

Integration is designed to be non-destructive - these hooks can be called from
existing endpoints without modifying the core business logic.

Usage:
    from backend.events.hooks import publish_task_created_event

    # In your existing task creation endpoint:
    async def create_task(task: Task, background_tasks: BackgroundTasks):
        # Existing logic to save task
        saved_task = db.save(task)

        # Add event publishing hook (non-blocking)
        background_tasks.add_task(
            publish_task_created_event,
            task_id=saved_task.id,
            user_id=saved_task.user_id,
            description=saved_task.description,
            is_complete=saved_task.is_complete,
            due_date=saved_task.due_date
        )

        return saved_task
"""

import logging
from datetime import datetime
from typing import Any, Dict, Optional

from .publisher import EventPublisher
from .schemas import (
    build_task_completed_event,
    build_task_created_event,
    build_task_deleted_event,
    build_task_updated_event,
)

logger = logging.getLogger(__name__)


async def publish_task_created_event(
    task_id: int,
    user_id: int,
    description: str,
    is_complete: bool = False,
    due_date: Optional[datetime] = None,
    recurring_definition_id: Optional[int] = None,
    created_at: Optional[datetime] = None
) -> bool:
    """
    Publish a task.created event to Kafka.

    This function is designed to be called as a FastAPI background task
    to avoid blocking the HTTP response.

    Args:
        task_id: ID of the created task
        user_id: ID of the user who created the task
        description: Task description
        is_complete: Whether the task is complete (default: False)
        due_date: Optional due date
        recurring_definition_id: Optional recurring task definition ID
        created_at: Optional creation timestamp (defaults to now)

    Returns:
        True if event was published successfully, False otherwise
    """
    try:
        event = build_task_created_event(
            task_id=task_id,
            user_id=user_id,
            description=description,
            is_complete=is_complete,
            due_date=due_date,
            recurring_definition_id=recurring_definition_id,
            created_at=created_at
        )

        publisher = EventPublisher()
        success = await publisher.publish_task_event(event)

        if success:
            logger.info(f"Published task.created event for task_id={task_id}")
        else:
            logger.warning(f"Failed to publish task.created event for task_id={task_id}")

        return success

    except Exception as e:
        logger.error(f"Error publishing task.created event for task_id={task_id}: {e}", exc_info=True)
        return False


async def publish_task_updated_event(
    task_id: int,
    user_id: int,
    changes: Dict[str, Dict[str, Any]],
    updated_at: Optional[datetime] = None
) -> bool:
    """
    Publish a task.updated event to Kafka.

    This function is designed to be called as a FastAPI background task
    to avoid blocking the HTTP response.

    Args:
        task_id: ID of the updated task
        user_id: ID of the user who updated the task
        changes: Dictionary of changes with old and new values
                 Format: {"field": {"old": old_value, "new": new_value}}
        updated_at: Optional update timestamp (defaults to now)

    Returns:
        True if event was published successfully, False otherwise

    Example:
        changes = {
            "description": {
                "old": "Buy groceries",
                "new": "Buy groceries and cook dinner"
            },
            "due_date": {
                "old": "2026-02-10T18:00:00Z",
                "new": "2026-02-10T19:00:00Z"
            }
        }
    """
    try:
        event = build_task_updated_event(
            task_id=task_id,
            user_id=user_id,
            changes=changes,
            updated_at=updated_at
        )

        publisher = EventPublisher()
        success = await publisher.publish_task_event(event)

        if success:
            logger.info(f"Published task.updated event for task_id={task_id}")
        else:
            logger.warning(f"Failed to publish task.updated event for task_id={task_id}")

        return success

    except Exception as e:
        logger.error(f"Error publishing task.updated event for task_id={task_id}: {e}", exc_info=True)
        return False


async def publish_task_completed_event(
    task_id: int,
    user_id: int,
    completed_at: Optional[datetime] = None
) -> bool:
    """
    Publish a task.completed event to Kafka.

    This function is designed to be called as a FastAPI background task
    to avoid blocking the HTTP response.

    Args:
        task_id: ID of the completed task
        user_id: ID of the user who completed the task
        completed_at: Optional completion timestamp (defaults to now)

    Returns:
        True if event was published successfully, False otherwise
    """
    try:
        event = build_task_completed_event(
            task_id=task_id,
            user_id=user_id,
            completed_at=completed_at
        )

        publisher = EventPublisher()
        success = await publisher.publish_task_event(event)

        if success:
            logger.info(f"Published task.completed event for task_id={task_id}")
        else:
            logger.warning(f"Failed to publish task.completed event for task_id={task_id}")

        return success

    except Exception as e:
        logger.error(f"Error publishing task.completed event for task_id={task_id}: {e}", exc_info=True)
        return False


async def publish_task_deleted_event(
    task_id: int,
    user_id: int,
    deleted_at: Optional[datetime] = None
) -> bool:
    """
    Publish a task.deleted event to Kafka.

    This function is designed to be called as a FastAPI background task
    to avoid blocking the HTTP response.

    Args:
        task_id: ID of the deleted task
        user_id: ID of the user who deleted the task
        deleted_at: Optional deletion timestamp (defaults to now)

    Returns:
        True if event was published successfully, False otherwise
    """
    try:
        event = build_task_deleted_event(
            task_id=task_id,
            user_id=user_id,
            deleted_at=deleted_at
        )

        publisher = EventPublisher()
        success = await publisher.publish_task_event(event)

        if success:
            logger.info(f"Published task.deleted event for task_id={task_id}")
        else:
            logger.warning(f"Failed to publish task.deleted event for task_id={task_id}")

        return success

    except Exception as e:
        logger.error(f"Error publishing task.deleted event for task_id={task_id}: {e}", exc_info=True)
        return False


# Helper function to compute changes between old and new task states

def compute_task_changes(old_task: dict, new_task: dict) -> Dict[str, Dict[str, Any]]:
    """
    Compute changes between old and new task states.

    This helper function compares two task dictionaries and returns
    a changes dictionary suitable for task.updated events.

    Args:
        old_task: Dictionary representing the old task state
        new_task: Dictionary representing the new task state

    Returns:
        Dictionary of changes with format: {"field": {"old": value, "new": value}}

    Example:
        old_task = {"description": "Buy groceries", "is_complete": False}
        new_task = {"description": "Buy groceries and cook", "is_complete": False}
        changes = compute_task_changes(old_task, new_task)
        # Returns: {"description": {"old": "Buy groceries", "new": "Buy groceries and cook"}}
    """
    changes = {}

    # Fields to track for changes
    tracked_fields = ["description", "is_complete", "due_date", "recurring_definition_id"]

    for field in tracked_fields:
        old_value = old_task.get(field)
        new_value = new_task.get(field)

        # Only include if value actually changed
        if old_value != new_value:
            changes[field] = {
                "old": old_value,
                "new": new_value
            }

    return changes
