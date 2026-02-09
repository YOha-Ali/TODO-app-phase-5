"""
Notification Service - FastAPI Application

This service manages notification delivery to users.
It listens to reminder.triggered events and delivers notifications via various channels.
"""

import logging
from contextlib import asynccontextmanager
from typing import List

from fastapi import FastAPI, Depends, HTTPException, status
from sqlmodel import Session, SQLModel, create_engine, select

from config import settings
from consumer import consumer_router
from health import health_router
from models import Notification, NotificationRead, DeliveryStatus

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

    Handles startup and shutdown tasks.
    """
    logger.info(f"Starting {settings.service_name} service")

    # Create database tables (if not exists)
    SQLModel.metadata.create_all(engine)

    logger.info(f"{settings.service_name} service started successfully")

    yield

    logger.info(f"Shutting down {settings.service_name} service")
    logger.info(f"{settings.service_name} service stopped")


# Create FastAPI application
app = FastAPI(
    title="Notification Service",
    description="Manages notification delivery to users",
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


@app.get("/notifications", response_model=List[NotificationRead])
async def list_notifications(
    user_id: int = None,
    delivery_status: DeliveryStatus = None,
    limit: int = 50,
    db_session: Session = Depends(get_db_session)
):
    """
    List notifications.

    Args:
        user_id: Filter by user ID (optional)
        delivery_status: Filter by delivery status (optional)
        limit: Maximum number of notifications to return
        db_session: Database session

    Returns:
        List of notifications
    """
    statement = select(Notification).order_by(Notification.created_at.desc()).limit(limit)

    if user_id is not None:
        statement = statement.where(Notification.user_id == user_id)

    if delivery_status is not None:
        statement = statement.where(Notification.delivery_status == delivery_status)

    notifications = db_session.exec(statement).all()
    return notifications


@app.get("/notifications/{notification_id}", response_model=NotificationRead)
async def get_notification(
    notification_id: int,
    db_session: Session = Depends(get_db_session)
):
    """
    Get a notification by ID.

    Args:
        notification_id: Notification ID
        db_session: Database session

    Returns:
        Notification
    """
    notification = db_session.get(Notification, notification_id)

    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Notification {notification_id} not found"
        )

    return notification


@app.patch("/notifications/{notification_id}/read", response_model=NotificationRead)
async def mark_notification_read(
    notification_id: int,
    db_session: Session = Depends(get_db_session)
):
    """
    Mark a notification as read.

    Args:
        notification_id: Notification ID
        db_session: Database session

    Returns:
        Updated notification
    """
    notification = db_session.get(Notification, notification_id)

    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Notification {notification_id} not found"
        )

    # Mark as read
    from datetime import datetime
    notification.delivery_status = DeliveryStatus.READ
    notification.read_at = datetime.utcnow()
    db_session.add(notification)
    db_session.commit()
    db_session.refresh(notification)

    logger.info(f"Marked notification {notification_id} as read")

    return notification


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
