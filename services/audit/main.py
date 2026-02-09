"""
Audit Service - FastAPI Application

This service manages immutable audit logs for all task operations.
It listens to all task events and logs them to an audit trail.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlmodel import Session, SQLModel, create_engine

from config import settings
from consumer import consumer_router
from health import health_router
from query import query_router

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
    title="Audit Service",
    description="Manages immutable audit logs for all task operations",
    version="1.0.0",
    lifespan=lifespan
)

# Include routers
app.include_router(health_router, tags=["Health"])
app.include_router(consumer_router, tags=["Events"])
app.include_router(query_router, tags=["Query"])


# Root endpoint

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": settings.service_name,
        "version": "1.0.0",
        "status": "running",
        "description": "Immutable audit log service for task operations"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
