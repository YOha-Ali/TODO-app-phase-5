"""
Kafka Consumer for Task Events

This module handles consuming task.created events from Kafka via Dapr pubsub.
When a task is created with a recurring_definition_id, it updates the last_run_at
timestamp for that recurring task definition.
"""

import logging
from datetime import datetime
from typing import Dict, Any

from fastapi import APIRouter, Request
from sqlmodel import Session, select

from config import settings
from models import RecurringTaskDefinition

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
        }
    ]
    logger.info(f"Dapr subscriptions configured: {subscriptions}")
    return subscriptions


@consumer_router.post("/events/task-created")
async def handle_task_created(request: Request):
    """
    Handle task.created events from Kafka.

    When a task is created with a recurring_definition_id, this handler
    updates the last_run_at timestamp for that recurring task definition.

    Args:
        request: FastAPI request containing CloudEvent

    Returns:
        Success response
    """
    try:
        # Parse CloudEvent from request
        event = await request.json()

        logger.info(f"Received task.created event: id={event.get('id')}")

        # Extract event data
        data = event.get("data", {})
        task_id = data.get("task_id")
        recurring_definition_id = data.get("recurring_definition_id")

        # Only process if task was created from a recurring definition
        if not recurring_definition_id:
            logger.debug(f"Task {task_id} is not from a recurring definition, skipping")
            return {"status": "success", "message": "Not a recurring task"}

        # Update last_run_at for the recurring task definition
        await update_last_run_at(recurring_definition_id)

        logger.info(
            f"Updated last_run_at for recurring task definition {recurring_definition_id}"
        )

        return {
            "status": "success",
            "message": f"Updated recurring task definition {recurring_definition_id}"
        }

    except Exception as e:
        logger.error(f"Error handling task.created event: {e}", exc_info=True)
        # Return success to avoid Dapr retries (event is logged for manual investigation)
        return {"status": "error", "message": str(e)}


async def update_last_run_at(definition_id: int):
    """
    Update the last_run_at timestamp for a recurring task definition.

    Args:
        definition_id: ID of the recurring task definition
    """
    from main import get_db_session  # Import here to avoid circular dependency

    try:
        db_session = next(get_db_session())

        # Get recurring task definition
        statement = select(RecurringTaskDefinition).where(
            RecurringTaskDefinition.id == definition_id
        )
        definition = db_session.exec(statement).first()

        if not definition:
            logger.warning(f"Recurring task definition {definition_id} not found")
            return

        # Update last_run_at
        definition.last_run_at = datetime.utcnow()
        db_session.add(definition)
        db_session.commit()

        logger.info(f"Updated last_run_at for recurring task {definition_id}")

    except Exception as e:
        logger.error(f"Failed to update last_run_at for {definition_id}: {e}", exc_info=True)
        raise
