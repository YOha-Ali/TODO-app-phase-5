"""
Health Check Endpoints for Notification Service

This module provides health check endpoints for Kubernetes liveness and readiness probes.
"""

import logging
from datetime import datetime

from fastapi import APIRouter, status
from sqlmodel import Session, select

from config import settings
from models import Notification

logger = logging.getLogger(__name__)

# Create router for health checks
health_router = APIRouter()


@health_router.get("/health")
async def health_check():
    """
    Liveness probe endpoint.

    This endpoint checks if the service is alive and responding.
    Used by Kubernetes to determine if the pod should be restarted.

    Returns:
        Health status
    """
    return {
        "status": "healthy",
        "service": settings.service_name,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }


@health_router.get("/health/ready")
async def readiness_check():
    """
    Readiness probe endpoint.

    This endpoint checks if the service is ready to accept traffic.
    Used by Kubernetes to determine if the pod should receive requests.

    Checks:
    - Database connectivity

    Returns:
        Readiness status
    """
    from main import get_db_session  # Import here to avoid circular dependency

    checks = {
        "database": False
    }

    # Check database connectivity
    try:
        db_session = next(get_db_session())
        # Simple query to verify database connection
        statement = select(Notification).limit(1)
        db_session.exec(statement).first()
        checks["database"] = True
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        checks["database"] = False

    # Service is ready if all checks pass
    all_healthy = all(checks.values())

    response = {
        "status": "ready" if all_healthy else "not_ready",
        "service": settings.service_name,
        "checks": checks,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }

    status_code = status.HTTP_200_OK if all_healthy else status.HTTP_503_SERVICE_UNAVAILABLE

    return response, status_code
