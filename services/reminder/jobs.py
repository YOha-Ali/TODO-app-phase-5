"""
Dapr Jobs API Integration for Reminder Service

This module manages reminder scheduling using Dapr Jobs API (alpha) with
APScheduler as a fallback for production stability.
"""

import logging
from datetime import datetime, timedelta
from typing import Optional

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from apscheduler.triggers.date import DateTrigger
from dapr.clients import DaprClient
from sqlmodel import Session, select

from config import settings
from models import ReminderSchedule, ReminderStatus, ReminderTriggeredEvent

logger = logging.getLogger(__name__)


class ReminderJobScheduler:
    """
    Manages reminder scheduling using APScheduler.

    This class handles:
    - Scheduling reminders at specific times
    - Triggering reminders and publishing events
    - Cancelling reminders when tasks are completed/deleted
    """

    def __init__(self, database_url: str):
        """
        Initialize the scheduler.

        Args:
            database_url: PostgreSQL connection string for job store
        """
        # Configure job store
        jobstores = {
            'default': SQLAlchemyJobStore(url=database_url)
        }

        # Configure scheduler
        self.scheduler = AsyncIOScheduler(
            jobstores=jobstores,
            timezone=settings.scheduler_timezone,
            job_defaults={
                'coalesce': True,
                'max_instances': 1,
                'misfire_grace_time': settings.scheduler_misfire_grace_time
            }
        )

        logger.info("Reminder job scheduler initialized")

    def start(self):
        """Start the scheduler"""
        if not self.scheduler.running:
            self.scheduler.start()
            logger.info("Reminder job scheduler started")

    def shutdown(self):
        """Shutdown the scheduler"""
        if self.scheduler.running:
            self.scheduler.shutdown()
            logger.info("Reminder job scheduler stopped")

    async def schedule_reminder(
        self,
        reminder: ReminderSchedule,
        task_description: str
    ):
        """
        Schedule a reminder to be triggered at the specified time.

        Args:
            reminder: Reminder schedule
            task_description: Task description for the reminder
        """
        try:
            # Create trigger for the reminder time
            trigger = DateTrigger(run_date=reminder.reminder_time)

            # Add job to scheduler
            job_id = f"reminder-{reminder.id}"
            self.scheduler.add_job(
                func=self._trigger_reminder,
                trigger=trigger,
                args=[reminder.id, reminder.task_id, reminder.user_id, task_description, reminder.due_date],
                id=job_id,
                replace_existing=True,
                name=f"Reminder for task {reminder.task_id}"
            )

            logger.info(
                f"Scheduled reminder: id={reminder.id}, task_id={reminder.task_id}, "
                f"reminder_time={reminder.reminder_time}"
            )

        except Exception as e:
            logger.error(f"Failed to schedule reminder {reminder.id}: {e}", exc_info=True)
            raise

    def cancel_reminder(self, reminder_id: int):
        """
        Cancel a scheduled reminder.

        Args:
            reminder_id: ID of the reminder to cancel
        """
        try:
            job_id = f"reminder-{reminder_id}"
            self.scheduler.remove_job(job_id)
            logger.info(f"Cancelled reminder: id={reminder_id}")
        except Exception as e:
            logger.warning(f"Failed to cancel reminder {reminder_id}: {e}")

    async def _trigger_reminder(
        self,
        reminder_id: int,
        task_id: int,
        user_id: int,
        task_description: str,
        due_date: datetime
    ):
        """
        Trigger a reminder by publishing a reminder.triggered event to Kafka.

        This method is called by APScheduler when a reminder is due.

        Args:
            reminder_id: Reminder ID
            task_id: Task ID
            user_id: User ID
            task_description: Task description
            due_date: Task due date
        """
        try:
            logger.info(f"Triggering reminder: id={reminder_id}, task_id={task_id}")

            # Determine reminder type (upcoming or overdue)
            now = datetime.utcnow()
            reminder_type = "overdue" if now > due_date else "upcoming"

            # Create reminder.triggered event data
            event_data = ReminderTriggeredEvent(
                reminder_id=reminder_id,
                task_id=task_id,
                user_id=user_id,
                task_description=task_description,
                due_date=due_date.isoformat() + "Z",
                reminder_type=reminder_type
            )

            # Build CloudEvent
            cloud_event = {
                "specversion": "1.0",
                "type": "com.todo.reminders.triggered",
                "source": "reminder-service",
                "id": f"reminder-{reminder_id}-{int(now.timestamp())}",
                "time": now.isoformat() + "Z",
                "datacontenttype": "application/json",
                "subject": f"reminders/{reminder_id}",
                "data": event_data.model_dump()
            }

            # Publish event to Kafka via Dapr
            dapr_client = DaprClient()
            dapr_client.publish_event(
                pubsub_name=settings.dapr_pubsub_name,
                topic_name=settings.kafka_topic_reminder_triggered,
                data=cloud_event,
                data_content_type="application/json"
            )

            logger.info(f"Published reminder.triggered event for reminder {reminder_id}")

            # Update reminder status in database
            await self._update_reminder_status(reminder_id)

        except Exception as e:
            logger.error(
                f"Error triggering reminder {reminder_id}: {e}",
                exc_info=True
            )

    async def _update_reminder_status(self, reminder_id: int):
        """
        Update reminder status to TRIGGERED in database.

        Args:
            reminder_id: Reminder ID
        """
        from main import get_db_session  # Import here to avoid circular dependency

        try:
            db_session = next(get_db_session())

            # Get reminder
            statement = select(ReminderSchedule).where(ReminderSchedule.id == reminder_id)
            reminder = db_session.exec(statement).first()

            if reminder:
                reminder.status = ReminderStatus.TRIGGERED
                reminder.triggered_at = datetime.utcnow()
                db_session.add(reminder)
                db_session.commit()
                logger.info(f"Updated reminder {reminder_id} status to TRIGGERED")

        except Exception as e:
            logger.error(f"Failed to update reminder status for {reminder_id}: {e}", exc_info=True)

    async def sync_reminders_from_database(self, db_session: Session):
        """
        Sync scheduler jobs with scheduled reminders from database.

        This method should be called on startup to restore scheduled reminders.

        Args:
            db_session: Database session
        """
        try:
            # Get all scheduled reminders that haven't been triggered yet
            statement = select(ReminderSchedule).where(
                ReminderSchedule.status == ReminderStatus.SCHEDULED,
                ReminderSchedule.reminder_time > datetime.utcnow()
            )
            reminders = db_session.exec(statement).all()

            logger.info(f"Syncing {len(reminders)} scheduled reminders")

            # Schedule each reminder
            # Note: We don't have task_description here, so we'll use a placeholder
            # In production, you might want to fetch task details via Dapr service invocation
            for reminder in reminders:
                await self.schedule_reminder(
                    reminder,
                    task_description=f"Task {reminder.task_id}"
                )

            logger.info("Reminder sync completed")

        except Exception as e:
            logger.error(f"Failed to sync reminders: {e}", exc_info=True)


# Global scheduler instance
_scheduler_instance: Optional[ReminderJobScheduler] = None


def get_job_scheduler() -> ReminderJobScheduler:
    """
    Get or create the global scheduler instance.

    Returns:
        ReminderJobScheduler instance
    """
    global _scheduler_instance
    if _scheduler_instance is None:
        _scheduler_instance = ReminderJobScheduler(settings.database_url)
    return _scheduler_instance
