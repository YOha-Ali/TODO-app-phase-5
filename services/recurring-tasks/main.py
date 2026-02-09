"""
Recurring Tasks Service - FastAPI Application

This service manages recurring task definitions and automatically creates
task instances based on cron schedules using APScheduler.
"""

import logging
from contextlib import asynccontextmanager
from typing import List

from fastapi import FastAPI, Depends, HTTPException, status
from sqlmodel import Session, SQLModel, create_engine, select

from config import settings
from consumer import consumer_router
from health import health_router
from models import (
    RecurringTaskDefinition,
    RecurringTaskDefinitionCreate,
    RecurringTaskDefinitionUpdate,
    RecurringTaskDefinitionRead
)
from scheduler import get_scheduler, RecurringTaskScheduler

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
    - Sync jobs from database
    - Shutdown scheduler on exit
    """
    logger.info(f"Starting {settings.service_name} service")

    # Create database tables (if not exists)
    SQLModel.metadata.create_all(engine)

    # Start scheduler
    scheduler = get_scheduler()
    scheduler.start()

    # Sync jobs from database
    with Session(engine) as session:
        await scheduler.sync_jobs_from_database(session)

    logger.info(f"{settings.service_name} service started successfully")

    yield

    # Shutdown scheduler
    logger.info(f"Shutting down {settings.service_name} service")
    scheduler.shutdown()
    logger.info(f"{settings.service_name} service stopped")


# Create FastAPI application
app = FastAPI(
    title="Recurring Tasks Service",
    description="Manages recurring task definitions and automatically creates task instances",
    version="1.0.0",
    lifespan=lifespan
)

# Include routers
app.include_router(health_router, tags=["Health"])
app.include_router(consumer_router, tags=["Events"])


# API Endpoints

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": settings.service_name,
        "version": "1.0.0",
        "status": "running"
    }


@app.post(
    "/recurring-tasks",
    response_model=RecurringTaskDefinitionRead,
    status_code=status.HTTP_201_CREATED
)
async def create_recurring_task(
    definition: RecurringTaskDefinitionCreate,
    db_session: Session = Depends(get_db_session)
):
    """
    Create a new recurring task definition.

    Args:
        definition: Recurring task definition data
        db_session: Database session

    Returns:
        Created recurring task definition
    """
    try:
        # Create database record
        db_definition = RecurringTaskDefinition(**definition.model_dump())
        db_session.add(db_definition)
        db_session.commit()
        db_session.refresh(db_definition)

        # Add to scheduler if active
        if db_definition.is_active:
            scheduler = get_scheduler()
            await scheduler.add_recurring_task(db_definition, db_session)

        logger.info(f"Created recurring task definition: id={db_definition.id}")

        return db_definition

    except Exception as e:
        logger.error(f"Failed to create recurring task: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create recurring task: {str(e)}"
        )


@app.get("/recurring-tasks", response_model=List[RecurringTaskDefinitionRead])
async def list_recurring_tasks(
    user_id: int = None,
    is_active: bool = None,
    db_session: Session = Depends(get_db_session)
):
    """
    List recurring task definitions.

    Args:
        user_id: Filter by user ID (optional)
        is_active: Filter by active status (optional)
        db_session: Database session

    Returns:
        List of recurring task definitions
    """
    statement = select(RecurringTaskDefinition)

    if user_id is not None:
        statement = statement.where(RecurringTaskDefinition.user_id == user_id)

    if is_active is not None:
        statement = statement.where(RecurringTaskDefinition.is_active == is_active)

    definitions = db_session.exec(statement).all()
    return definitions


@app.get("/recurring-tasks/{definition_id}", response_model=RecurringTaskDefinitionRead)
async def get_recurring_task(
    definition_id: int,
    db_session: Session = Depends(get_db_session)
):
    """
    Get a recurring task definition by ID.

    Args:
        definition_id: Recurring task definition ID
        db_session: Database session

    Returns:
        Recurring task definition
    """
    definition = db_session.get(RecurringTaskDefinition, definition_id)

    if not definition:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Recurring task definition {definition_id} not found"
        )

    return definition


@app.put("/recurring-tasks/{definition_id}", response_model=RecurringTaskDefinitionRead)
async def update_recurring_task(
    definition_id: int,
    update_data: RecurringTaskDefinitionUpdate,
    db_session: Session = Depends(get_db_session)
):
    """
    Update a recurring task definition.

    Args:
        definition_id: Recurring task definition ID
        update_data: Update data
        db_session: Database session

    Returns:
        Updated recurring task definition
    """
    definition = db_session.get(RecurringTaskDefinition, definition_id)

    if not definition:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Recurring task definition {definition_id} not found"
        )

    # Update fields
    update_dict = update_data.model_dump(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(definition, key, value)

    definition.updated_at = datetime.utcnow()
    db_session.add(definition)
    db_session.commit()
    db_session.refresh(definition)

    # Update scheduler job
    scheduler = get_scheduler()
    if definition.is_active:
        await scheduler.add_recurring_task(definition, db_session)
    else:
        scheduler.remove_recurring_task(definition_id)

    logger.info(f"Updated recurring task definition: id={definition_id}")

    return definition


@app.delete("/recurring-tasks/{definition_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_recurring_task(
    definition_id: int,
    db_session: Session = Depends(get_db_session)
):
    """
    Delete a recurring task definition.

    Args:
        definition_id: Recurring task definition ID
        db_session: Database session
    """
    definition = db_session.get(RecurringTaskDefinition, definition_id)

    if not definition:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Recurring task definition {definition_id} not found"
        )

    # Remove from scheduler
    scheduler = get_scheduler()
    scheduler.remove_recurring_task(definition_id)

    # Delete from database
    db_session.delete(definition)
    db_session.commit()

    logger.info(f"Deleted recurring task definition: id={definition_id}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
