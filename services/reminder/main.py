"""
Reminder Service - FastAPI Application

This service manages reminder schedules for tasks with due dates.
It listens to task events and automatically schedules reminders.
"""

import logging
from contextlib import asynccontextmanager
from datetime import datetime, timedelta
from typing import List

from fastapi import FastAPI, Request
from sqlmodel import Session, SQLModel, create_engine, select

from config import settings
from health import health_router
from jobs import get_job_scheduler, ReminderJobScheduler
from models import ReminderSchedule, ReminderStatus

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Database engine
engine = create_engine(settings.database_url, echo=False)


def get_db_session():
    """Database session dependency"""
    with Session(engine) as session:
        yield session


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.

    Handles startup and shutdown tasks:
    - Start scheduler on startup
    - Sync reminders from database
    - Shutdown scheduler on exit
    """
    logger.info(f"Starting {settings.service_name} service")

    # Create database tables (if not exists)
    SQLModel.metadata.create_all(engine)

    # Start scheduler
    scheduler = get_job_scheduler()
    scheduler.start()

    # Sync reminders from database
    with Session(engine) as session:
        await scheduler.sync_reminders_from_database(session)

    logger.info(f"{settings.service_name} service started successfully")

    yield

    # Shutdown scheduler
    logger.info(f"Shutting down {settings.service_name} service")
    scheduler.shutdown()
    logger.info(f"{settings.service_name} service stopped")


# Create FastAPI application
app = FastAPI(
    title="Reminder Service",
    description="Manages reminder schedules for tasks with due dates",
    version="1.0.0",
    lifespan=lifespan
)

# Include routers
app.include_router(health_router, tags=["Health"])


# Dapr Pubsub Subscription Configuration

@app.get("/dapr/subscribe")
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


# Event Handlers

@app.post("/events/task-created")
async def handle_task_created(request: Request):
    """
    Handle task.created events from Kafka.

    When a task is created with a due_date, schedule a reminder.

    Args:
        request: FastAPI request containing CloudEvent

    Returns:
        Success response
    """
    try:
        event = await request.json()
        logger.info(f"Received task.created event: id={event.get('id')}")

        data = event.get("data", {})
        task_id = data.get("task_id")
        user_id = data.get("user_id")
        description = data.get("description")
        due_date_str = data.get("due_date")

        # Only schedule reminder if task has a due date
        if not due_date_str:
            logger.debug(f"Task {task_id} has no due date, skipping reminder")
            return {"status": "success", "message": "No due date"}

        # Parse due date
        due_date = datetime.fromisoformat(due_date_str.replace("Z", "+00:00"))

        # Calculate reminder time (default: 1 hour before due date)
        offset_minutes = settings.default_reminder_offset_hours * 60
        reminder_time = due_date - timedelta(minutes=offset_minutes)

        # Don't schedule if reminder time is in the past
        if reminder_time < datetime.utcnow():
            logger.debug(f"Reminder time for task {task_id} is in the past, skipping")
            return {"status": "success", "message": "Reminder time in past"}

        # Create reminder schedule
        db_session = next(get_db_session())
        reminder = ReminderSchedule(
            task_id=task_id,
            user_id=user_id,
            due_date=due_date,
            reminder_time=reminder_time,
            offset_minutes=offset_minutes,
            status=ReminderStatus.SCHEDULED
        )
        db_session.add(reminder)
        db_session.commit()
        db_session.refresh(reminder)

        # Schedule reminder job
        scheduler = get_job_scheduler()
        await scheduler.schedule_reminder(reminder, description)

        logger.info(f"Scheduled reminder for task {task_id}: reminder_id={reminder.id}")

        return {"status": "success", "reminder_id": reminder.id}

    except Exception as e:
        logger.error(f"Error handling task.created event: {e}", exc_info=True)
        return {"status": "error", "message": str(e)}


@app.post("/events/task-updated")
async def handle_task_updated(request: Request):
    """
    Handle task.updated events from Kafka.

    If the due_date changed, reschedule the reminder.

    Args:
        request: FastAPI request containing CloudEvent

    Returns:
        Success response
    """
    try:
        event = await request.json()
        logger.info(f"Received task.updated event: id={event.get('id')}")

        data = event.get("data", {})
        task_id = data.get("task_id")
        changes = data.get("changes", {})

        # Check if due_date changed
        if "due_date" not in changes:
            logger.debug(f"Task {task_id} due_date not changed, skipping")
            return {"status": "success", "message": "Due date not changed"}

        new_due_date_str = changes["due_date"]["new"]

        # Get existing reminder
        db_session = next(get_db_session())
        statement = select(ReminderSchedule).where(
            ReminderSchedule.task_id == task_id,
            ReminderSchedule.status == ReminderStatus.SCHEDULED
        )
        reminder = db_session.exec(statement).first()

        if not reminder:
            logger.debug(f"No scheduled reminder found for task {task_id}")
            return {"status": "success", "message": "No reminder to update"}

        # Parse new due date
        new_due_date = datetime.fromisoformat(new_due_date_str.replace("Z", "+00:00"))

        # Calculate new reminder time
        new_reminder_time = new_due_date - timedelta(minutes=reminder.offset_minutes)

        # Update reminder
        reminder.due_date = new_due_date
        reminder.reminder_time = new_reminder_time
        db_session.add(reminder)
        db_session.commit()

        # Reschedule reminder job
        scheduler = get_job_scheduler()
        await scheduler.schedule_reminder(reminder, f"Task {task_id}")

        logger.info(f"Rescheduled reminder for task {task_id}: new_time={new_reminder_time}")

        return {"status": "success", "reminder_id": reminder.id}

    except Exception as e:
        logger.error(f"Error handling task.updated event: {e}", exc_info=True)
        return {"status": "error", "message": str(e)}


@app.post("/events/task-completed")
async def handle_task_completed(request: Request):
    """
    Handle task.completed events from Kafka.

    Cancel any scheduled reminders for the completed task.

    Args:
        request: FastAPI request containing CloudEvent

    Returns:
        Success response
    """
    try:
        event = await request.json()
        logger.info(f"Received task.completed event: id={event.get('id')}")

        data = event.get("data", {})
        task_id = data.get("task_id")

        # Get scheduled reminder
        db_session = next(get_db_session())
        statement = select(ReminderSchedule).where(
            ReminderSchedule.task_id == task_id,
            ReminderSchedule.status == ReminderStatus.SCHEDULED
        )
        reminder = db_session.exec(statement).first()

        if not reminder:
            logger.debug(f"No scheduled reminder found for task {task_id}")
            return {"status": "success", "message": "No reminder to cancel"}

        # Cancel reminder
        reminder.status = ReminderStatus.CANCELLED
        db_session.add(reminder)
        db_session.commit()

        # Remove from scheduler
        scheduler = get_job_scheduler()
        scheduler.cancel_reminder(reminder.id)

        logger.info(f"Cancelled reminder for completed task {task_id}")

        return {"status": "success", "reminder_id": reminder.id}

    except Exception as e:
        logger.error(f"Error handling task.completed event: {e}", exc_info=True)
        return {"status": "error", "message": str(e)}


@app.post("/events/task-deleted")
async def handle_task_deleted(request: Request):
    """
    Handle task.deleted events from Kafka.

    Cancel any scheduled reminders for the deleted task.

    Args:
        request: FastAPI request containing CloudEvent

    Returns:
        Success response
    """
    try:
        event = await request.json()
        logger.info(f"Received task.deleted event: id={event.get('id')}")

        data = event.get("data", {})
        task_id = data.get("task_id")

        # Get scheduled reminder
        db_session = next(get_db_session())
        statement = select(ReminderSchedule).where(
            ReminderSchedule.task_id == task_id,
            ReminderSchedule.status == ReminderStatus.SCHEDULED
        )
        reminder = db_session.exec(statement).first()

        if not reminder:
            logger.debug(f"No scheduled reminder found for task {task_id}")
            return {"status": "success", "message": "No reminder to cancel"}

        # Cancel reminder
        reminder.status = ReminderStatus.CANCELLED
        db_session.add(reminder)
        db_session.commit()

        # Remove from scheduler
        scheduler = get_job_scheduler()
        scheduler.cancel_reminder(reminder.id)

        logger.info(f"Cancelled reminder for deleted task {task_id}")

        return {"status": "success", "reminder_id": reminder.id}

    except Exception as e:
        logger.error(f"Error handling task.deleted event: {e}", exc_info=True)
        return {"status": "error", "message": str(e)}


# Root endpoint

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": settings.service_name,
        "version": "1.0.0",
        "status": "running"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
