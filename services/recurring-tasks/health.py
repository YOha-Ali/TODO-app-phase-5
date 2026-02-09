"""
Health Check Endpoints for Recurring Tasks Service

This module provides health check endpoints for Kubernetes liveness and readiness probes.
"""

import logging
from datetime import datetime

from fastapi import APIRouter, status
from sqlmodel import Session, select

from config import settings
from models import RecurringTaskDefinition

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
    - Scheduler is running

    Returns:
        Readiness status
    """
    from main import get_db_session, get_scheduler  # Import here to avoid circular dependency

    checks = {
        "database": False,
        "scheduler": False
    }

    # Check database connectivity
    try:
        db_session = next(get_db_session())
        # Simple query to verify database connection
        statement = select(RecurringTaskDefinition).limit(1)
        db_session.exec(statement).first()
        checks["database"] = True
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        checks["database"] = False

    # Check scheduler is running
    try:
        scheduler = get_scheduler()
        checks["scheduler"] = scheduler.scheduler.running
    except Exception as e:
        logger.error(f"Scheduler health check failed: {e}")
        checks["scheduler"] = False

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


@health_router.get("/health/scheduler")
async def scheduler_status():
    """
    Scheduler status endpoint.

    Returns detailed information about the scheduler state.

    Returns:
        Scheduler status
    """
    from main import get_scheduler  # Import here to avoid circular dependency

    try:
        scheduler = get_scheduler()

        # Get scheduled jobs
        jobs = []
        for job in scheduler.scheduler.get_jobs():
            jobs.append({
                "id": job.id,
                "name": job.name,
                "next_run_time": job.next_run_time.isoformat() if job.next_run_time else None,
                "trigger": str(job.trigger)
            })

        return {
            "status": "running" if scheduler.scheduler.running else "stopped",
            "job_count": len(jobs),
            "jobs": jobs,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }

    except Exception as e:
        logger.error(f"Failed to get scheduler status: {e}", exc_info=True)
        return {
            "status": "error",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
