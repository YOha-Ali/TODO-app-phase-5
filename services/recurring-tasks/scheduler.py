"""
APScheduler Integration for Recurring Tasks

This module manages the APScheduler instance and job scheduling logic.
"""

import logging
from datetime import datetime
from typing import Optional

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from apscheduler.triggers.cron import CronTrigger
from croniter import croniter
from dapr.clients import DaprClient
from sqlmodel import Session, select

from config import settings
from models import RecurringTaskDefinition, TaskInstance

logger = logging.getLogger(__name__)


class RecurringTaskScheduler:
    """
    Manages APScheduler for recurring task execution.

    This class handles:
    - Scheduler initialization with PostgreSQL job store
    - Adding/removing jobs based on recurring task definitions
    - Creating task instances via Dapr service invocation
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
                'coalesce': settings.scheduler_coalesce,
                'max_instances': settings.scheduler_max_instances,
                'misfire_grace_time': settings.scheduler_misfire_grace_time
            }
        )

        logger.info("Recurring task scheduler initialized")

    def start(self):
        """Start the scheduler"""
        if not self.scheduler.running:
            self.scheduler.start()
            logger.info("Recurring task scheduler started")

    def shutdown(self):
        """Shutdown the scheduler"""
        if self.scheduler.running:
            self.scheduler.shutdown()
            logger.info("Recurring task scheduler stopped")

    async def add_recurring_task(
        self,
        definition: RecurringTaskDefinition,
        db_session: Session
    ):
        """
        Add a recurring task to the scheduler.

        Args:
            definition: Recurring task definition
            db_session: Database session for updating last_run_at
        """
        try:
            # Parse cron expression
            trigger = CronTrigger.from_crontab(
                definition.cron_expression,
                timezone=settings.scheduler_timezone
            )

            # Calculate next run time
            next_run = croniter(
                definition.cron_expression,
                datetime.utcnow()
            ).get_next(datetime)

            # Add job to scheduler
            job_id = f"recurring-task-{definition.id}"
            self.scheduler.add_job(
                func=self._create_task_instance,
                trigger=trigger,
                args=[definition.id, definition.user_id, definition.description],
                id=job_id,
                replace_existing=True,
                name=f"Recurring Task: {definition.description}"
            )

            # Update next_run_at in database
            definition.next_run_at = next_run
            db_session.add(definition)
            db_session.commit()

            logger.info(
                f"Added recurring task job: id={definition.id}, "
                f"cron={definition.cron_expression}, next_run={next_run}"
            )

        except Exception as e:
            logger.error(f"Failed to add recurring task {definition.id}: {e}", exc_info=True)
            raise

    def remove_recurring_task(self, definition_id: int):
        """
        Remove a recurring task from the scheduler.

        Args:
            definition_id: ID of the recurring task definition
        """
        try:
            job_id = f"recurring-task-{definition_id}"
            self.scheduler.remove_job(job_id)
            logger.info(f"Removed recurring task job: id={definition_id}")
        except Exception as e:
            logger.warning(f"Failed to remove recurring task {definition_id}: {e}")

    async def _create_task_instance(
        self,
        definition_id: int,
        user_id: int,
        description: str
    ):
        """
        Create a task instance via Dapr service invocation.

        This method is called by APScheduler when a recurring task is due.

        Args:
            definition_id: ID of the recurring task definition
            user_id: User ID
            description: Task description
        """
        try:
            logger.info(f"Creating task instance for recurring task {definition_id}")

            # Create task instance data
            task_data = TaskInstance(
                user_id=user_id,
                description=description,
                is_complete=False,
                recurring_definition_id=definition_id
            )

            # Call backend service to create task via Dapr
            dapr_client = DaprClient()
            response = dapr_client.invoke_method(
                app_id="todo-backend",
                method_name="tasks",
                data=task_data.model_dump_json(),
                http_verb="POST",
                content_type="application/json"
            )

            if response.status_code == 200 or response.status_code == 201:
                logger.info(
                    f"Successfully created task instance for recurring task {definition_id}"
                )
            else:
                logger.error(
                    f"Failed to create task instance: status={response.status_code}, "
                    f"response={response.text()}"
                )

        except Exception as e:
            logger.error(
                f"Error creating task instance for recurring task {definition_id}: {e}",
                exc_info=True
            )

    async def sync_jobs_from_database(self, db_session: Session):
        """
        Sync scheduler jobs with active recurring task definitions from database.

        This method should be called on startup to restore scheduled jobs.

        Args:
            db_session: Database session
        """
        try:
            # Get all active recurring task definitions
            statement = select(RecurringTaskDefinition).where(
                RecurringTaskDefinition.is_active == True
            )
            definitions = db_session.exec(statement).all()

            logger.info(f"Syncing {len(definitions)} active recurring tasks")

            # Add each definition to scheduler
            for definition in definitions:
                await self.add_recurring_task(definition, db_session)

            logger.info("Recurring task sync completed")

        except Exception as e:
            logger.error(f"Failed to sync recurring tasks: {e}", exc_info=True)


# Global scheduler instance
_scheduler_instance: Optional[RecurringTaskScheduler] = None


def get_scheduler() -> RecurringTaskScheduler:
    """
    Get or create the global scheduler instance.

    Returns:
        RecurringTaskScheduler instance
    """
    global _scheduler_instance
    if _scheduler_instance is None:
        _scheduler_instance = RecurringTaskScheduler(settings.database_url)
    return _scheduler_instance
