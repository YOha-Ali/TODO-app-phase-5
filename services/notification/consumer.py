"""
Kafka Consumer for Reminder Events

This module handles consuming reminder.triggered events from Kafka via Dapr pubsub.
When a reminder is triggered, it creates and delivers a notification to the user.
"""

import logging
from datetime import datetime

from fastapi import APIRouter, Request
from sqlmodel import Session

from channels import deliver_notification
from config import settings
from models import Notification, NotificationChannel, DeliveryStatus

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
            "topic": settings.kafka_topic_reminder_triggered,
            "route": "/events/reminder-triggered"
        }
    ]
    logger.info(f"Dapr subscriptions configured: {subscriptions}")
    return subscriptions


@consumer_router.post("/events/reminder-triggered")
async def handle_reminder_triggered(request: Request):
    """
    Handle reminder.triggered events from Kafka.

    When a reminder is triggered, create and deliver a notification to the user.

    Args:
        request: FastAPI request containing CloudEvent

    Returns:
        Success response
    """
    try:
        # Parse CloudEvent from request
        event = await request.json()

        logger.info(f"Received reminder.triggered event: id={event.get('id')}")

        # Extract event data
        data = event.get("data", {})
        reminder_id = data.get("reminder_id")
        task_id = data.get("task_id")
        user_id = data.get("user_id")
        task_description = data.get("task_description")
        due_date = data.get("due_date")
        reminder_type = data.get("reminder_type", "upcoming")

        # Create notification message
        if reminder_type == "upcoming":
            title = "Task Reminder"
            message = f"Your task '{task_description}' is due soon (due: {due_date})"
        else:  # overdue
            title = "Overdue Task"
            message = f"Your task '{task_description}' is overdue (was due: {due_date})"

        # Create notification in database
        from main import get_db_session  # Import here to avoid circular dependency

        db_session = next(get_db_session())
        notification = Notification(
            user_id=user_id,
            task_id=task_id,
            reminder_id=reminder_id,
            title=title,
            message=message,
            channel=NotificationChannel.IN_APP,
            delivery_status=DeliveryStatus.PENDING
        )
        db_session.add(notification)
        db_session.commit()
        db_session.refresh(notification)

        # Deliver notification
        success = await deliver_notification(notification)

        if success:
            # Update delivery status
            notification.delivery_status = DeliveryStatus.DELIVERED
            notification.delivered_at = datetime.utcnow()
            db_session.add(notification)
            db_session.commit()

            logger.info(
                f"Delivered notification for reminder {reminder_id}: "
                f"notification_id={notification.id}"
            )

            return {
                "status": "success",
                "notification_id": notification.id,
                "delivered": True
            }
        else:
            # Update retry count and status
            notification.retry_count += 1
            if notification.retry_count >= settings.notification_retry_attempts:
                notification.delivery_status = DeliveryStatus.FAILED
                notification.error_message = "Max retry attempts reached"
            db_session.add(notification)
            db_session.commit()

            logger.warning(
                f"Failed to deliver notification for reminder {reminder_id}: "
                f"notification_id={notification.id}, retry_count={notification.retry_count}"
            )

            return {
                "status": "error",
                "notification_id": notification.id,
                "delivered": False,
                "retry_count": notification.retry_count
            }

    except Exception as e:
        logger.error(f"Error handling reminder.triggered event: {e}", exc_info=True)
        # Return success to avoid Dapr retries (event is logged for manual investigation)
        return {"status": "error", "message": str(e)}
