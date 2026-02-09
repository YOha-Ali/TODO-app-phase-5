"""
Audit Log Query API

This module provides API endpoints for querying audit logs.
"""

import logging
from datetime import datetime, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlmodel import Session, select, func, desc

from models import AuditLogEntry, AuditLogEntryRead, AuditLogStats

logger = logging.getLogger(__name__)

# Create router for query endpoints
query_router = APIRouter()


@query_router.get("/audit-logs", response_model=List[AuditLogEntryRead])
async def list_audit_logs(
    task_id: Optional[int] = None,
    user_id: Optional[int] = None,
    action: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    limit: int = Query(default=100, le=1000),
    offset: int = 0,
    db_session: Session = Depends(lambda: None)  # Will be injected from main.py
):
    """
    Query audit logs with filters.

    Args:
        task_id: Filter by task ID
        user_id: Filter by user ID
        action: Filter by action (created/updated/completed/deleted)
        start_date: Filter by start date (inclusive)
        end_date: Filter by end date (inclusive)
        limit: Maximum number of entries to return (max 1000)
        offset: Number of entries to skip
        db_session: Database session

    Returns:
        List of audit log entries
    """
    from main import get_db_session  # Import here to avoid circular dependency
    db_session = next(get_db_session())

    statement = select(AuditLogEntry).order_by(desc(AuditLogEntry.created_at))

    # Apply filters
    if task_id is not None:
        statement = statement.where(AuditLogEntry.task_id == task_id)

    if user_id is not None:
        statement = statement.where(AuditLogEntry.user_id == user_id)

    if action is not None:
        statement = statement.where(AuditLogEntry.action == action)

    if start_date is not None:
        statement = statement.where(AuditLogEntry.event_time >= start_date)

    if end_date is not None:
        statement = statement.where(AuditLogEntry.event_time <= end_date)

    # Apply pagination
    statement = statement.limit(limit).offset(offset)

    # Execute query
    entries = db_session.exec(statement).all()

    return entries


@query_router.get("/audit-logs/{entry_id}", response_model=AuditLogEntryRead)
async def get_audit_log(
    entry_id: int,
    db_session: Session = Depends(lambda: None)
):
    """
    Get a specific audit log entry by ID.

    Args:
        entry_id: Audit log entry ID
        db_session: Database session

    Returns:
        Audit log entry
    """
    from main import get_db_session  # Import here to avoid circular dependency
    db_session = next(get_db_session())

    entry = db_session.get(AuditLogEntry, entry_id)

    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Audit log entry {entry_id} not found"
        )

    return entry


@query_router.get("/audit-logs/task/{task_id}/history", response_model=List[AuditLogEntryRead])
async def get_task_history(
    task_id: int,
    db_session: Session = Depends(lambda: None)
):
    """
    Get complete audit history for a specific task.

    Args:
        task_id: Task ID
        db_session: Database session

    Returns:
        List of audit log entries for the task (ordered by time)
    """
    from main import get_db_session  # Import here to avoid circular dependency
    db_session = next(get_db_session())

    statement = select(AuditLogEntry).where(
        AuditLogEntry.task_id == task_id
    ).order_by(AuditLogEntry.event_time)

    entries = db_session.exec(statement).all()

    return entries


@query_router.get("/audit-logs/user/{user_id}/activity", response_model=List[AuditLogEntryRead])
async def get_user_activity(
    user_id: int,
    days: int = Query(default=7, le=90),
    db_session: Session = Depends(lambda: None)
):
    """
    Get recent activity for a specific user.

    Args:
        user_id: User ID
        days: Number of days to look back (max 90)
        db_session: Database session

    Returns:
        List of audit log entries for the user
    """
    from main import get_db_session  # Import here to avoid circular dependency
    db_session = next(get_db_session())

    start_date = datetime.utcnow() - timedelta(days=days)

    statement = select(AuditLogEntry).where(
        AuditLogEntry.user_id == user_id,
        AuditLogEntry.event_time >= start_date
    ).order_by(desc(AuditLogEntry.event_time))

    entries = db_session.exec(statement).all()

    return entries


@query_router.get("/audit-logs/stats", response_model=AuditLogStats)
async def get_audit_stats(
    days: int = Query(default=30, le=90),
    db_session: Session = Depends(lambda: None)
):
    """
    Get audit log statistics.

    Args:
        days: Number of days to include in stats (max 90)
        db_session: Database session

    Returns:
        Audit log statistics
    """
    from main import get_db_session  # Import here to avoid circular dependency
    db_session = next(get_db_session())

    start_date = datetime.utcnow() - timedelta(days=days)

    # Total entries
    total_statement = select(func.count(AuditLogEntry.id)).where(
        AuditLogEntry.event_time >= start_date
    )
    total_entries = db_session.exec(total_statement).one()

    # Entries by action
    action_statement = select(
        AuditLogEntry.action,
        func.count(AuditLogEntry.id)
    ).where(
        AuditLogEntry.event_time >= start_date
    ).group_by(AuditLogEntry.action)

    action_results = db_session.exec(action_statement).all()
    entries_by_action = {action: count for action, count in action_results}

    # Entries by user (top 10)
    user_statement = select(
        AuditLogEntry.user_id,
        func.count(AuditLogEntry.id)
    ).where(
        AuditLogEntry.event_time >= start_date
    ).group_by(AuditLogEntry.user_id).order_by(desc(func.count(AuditLogEntry.id))).limit(10)

    user_results = db_session.exec(user_statement).all()
    entries_by_user = {user_id: count for user_id, count in user_results}

    # Oldest and newest entries
    oldest_statement = select(AuditLogEntry.event_time).where(
        AuditLogEntry.event_time >= start_date
    ).order_by(AuditLogEntry.event_time).limit(1)
    oldest_entry = db_session.exec(oldest_statement).first()

    newest_statement = select(AuditLogEntry.event_time).where(
        AuditLogEntry.event_time >= start_date
    ).order_by(desc(AuditLogEntry.event_time)).limit(1)
    newest_entry = db_session.exec(newest_statement).first()

    return AuditLogStats(
        total_entries=total_entries,
        entries_by_action=entries_by_action,
        entries_by_user=entries_by_user,
        oldest_entry=oldest_entry,
        newest_entry=newest_entry
    )
