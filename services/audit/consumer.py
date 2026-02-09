"""
Kafka Consumer for Task Events

This module handles consuming all task-related events from Kafka via Dapr pubsub.
All events are logged to the immutable audit_log_entries table.
"""

import logging
from datetime import datetime

from fastapi import APIRouter, Request
from sqlmodel import Session

from config import settings
from models import AuditLogEntry

logger = logging.getLogger(__name__)

# Create router for Dapr pubsub subscriptions
consumer_router = APIRouter()


@consumer_router.get("/dapr/subscribe")
async def subscribe():
    """
    Dapr pubsub subscription endpoint.

    This endpoint tells Dapr which topics this service subscribes to.

    Returns:
        List of subscription configurations
    """
    subscriptions = [
        {
            "pubsubname": settings.dapr_pubsub_name,
            "topic": settings.kafka_topic_task_created,
            "route": "/events/task-created"
        },
        {
            "pubsubname": settings.dapr_pubsub_name,
            "topic": settings.kafka_topic_task_updated,
            "route": "/events/task-updated"
        },
        {
            "pubsubname": settings.dapr_pubsub_name,
            "topic": settings.kafka_topic_task_completed,
            "route": "/events/task-completed"
        },
        {
            "pubsubname": settings.dapr_pubsub_name,
            "topic": settings.kafka_topic_task_deleted,
            "route": "/events/task-deleted"
        }
    ]
    logger.info(f"Dapr subscriptions configured: {subscriptions}")
    return subscriptions


async def log_event(event: dict, action: str):
    """
    Log an event to the audit log.

    This function is idempotent - duplicate events (same event_id) are ignored.

    Args:
        event: CloudEvent dictionary
        action: Action performed (created/updated/completed/deleted)
    """
    from main import get_db_session  # Import here to avoid circular dependency

    try:
        # Extract event metadata
        event_id = event.get("id")
        event_type = event.get("type")
        event_source = event.get("source")
        event_time_str = event.get("time")
        event_data = event.get("data", {})

        # Parse event time
        event_time = datetime.fromisoformat(event_time_str.replace("Z", "+00:00"))

        # Extract task and user information
        task_id = event_data.get("task_id")
        user_id = event_data.get("user_id")

        if not task_id or not user_id:
            logger.warning(f"Event {event_id} missing task_id or user_id, skipping audit log")
            return

        # Create audit log entry
        db_session = next(get_db_session())

        # Check if event already logged (idempotency)
        from sqlmodel import select
        statement = select(AuditLogEntry).where(AuditLogEntry.event_id == event_id)
        existing = db_session.exec(statement).first()

        if existing:
            logger.debug(f"Event {event_id} already logged, skipping (idempotent)")
            return

        # Create new audit log entry
        audit_entry = AuditLogEntry(
            event_id=event_id,
            event_type=event_type,
            event_source=event_source,
            event_time=event_time,
            task_id=task_id,
            user_id=user_id,
            action=action,
            event_data=event_data
        )

        db_session.add(audit_entry)
        db_session.commit()

        logger.info(
            f"Logged {action} event to audit log: "
            f"event_id={event_id}, task_id={task_id}, user_id={user_id}"
        )

    except Exception as e:
        logger.error(f"Failed to log event to audit log: {e}", exc_info=True)
        # Don't raise - we don't want to block event processing


@consumer_router.post("/events/task-created")
async def handle_task_created(request: Request):
    """
    Handle task.created events from Kafka.

    Args:
        request: FastAPI request containing CloudEvent

    Returns:
        Success response
    """
    try:
        event = await request.json()
        logger.info(f"Received task.created event: id={event.get('id')}")

        await log_event(event, action="created")

        return {"status": "success"}

    except Exception as e:
        logger.error(f"Error handling task.created event: {e}", exc_info=True)
        return {"status": "error", "message": str(e)}


@consumer_router.post("/events/task-updated")
async def handle_task_updated(request: Request):
    """
    Handle task.updated events from Kafka.

    Args:
        request: FastAPI request containing CloudEvent

    Returns:
        Success response
    """
    try:
        event = await request.json()
        logger.info(f"Received task.updated event: id={event.get('id')}")

        await log_event(event, action="updated")

        return {"status": "success"}

    except Exception as e:
        logger.error(f"Error handling task.updated event: {e}", exc_info=True)
        return {"status": "error", "message": str(e)}


@consumer_router.post("/events/task-completed")
async def handle_task_completed(request: Request):
    """
    Handle task.completed events from Kafka.

    Args:
        request: FastAPI request containing CloudEvent

    Returns:
        Success response
    """
    try:
        event = await request.json()
        logger.info(f"Received task.completed event: id={event.get('id')}")

        await log_event(event, action="completed")

        return {"status": "success"}

    except Exception as e:
        logger.error(f"Error handling task.completed event: {e}", exc_info=True)
        return {"status": "error", "message": str(e)}


@consumer_router.post("/events/task-deleted")
async def handle_task_deleted(request: Request):
    """
    Handle task.deleted events from Kafka.

    Args:
        request: FastAPI request containing CloudEvent

    Returns:
        Success response
    """
    try:
        event = await request.json()
        logger.info(f"Received task.deleted event: id={event.get('id')}")

        await log_event(event, action="deleted")

        return {"status": "success"}

    except Exception as e:
        logger.error(f"Error handling task.deleted event: {e}", exc_info=True)
        return {"status": "error", "message": str(e)}
