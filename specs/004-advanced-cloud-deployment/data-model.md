# Data Model: Phase V - Advanced Cloud Deployment

**Feature**: Phase V - Advanced Cloud Deployment
**Date**: 2026-02-09
**Status**: Complete

## Overview

This document defines all data entities, relationships, and database schemas for Phase V. All new entities are additive and do not modify existing Task and User tables from Phase II.

---

## Entity Relationship Diagram

```
┌─────────────────┐
│  User (existing)│
└────────┬────────┘
         │
         │ 1:N
         │
┌────────▼────────────────────┐
│  Task (existing)            │
│  - id                       │
│  - user_id (FK)             │
│  - description              │
│  - is_complete              │
│  - due_date (NEW)           │◄──────────┐
│  - recurring_definition_id  │           │
│    (NEW, nullable FK)       │           │
└─────────────────────────────┘           │
         │                                │
         │ 1:N                            │
         │                                │
┌────────▼─────────────────────┐          │
│  RecurringTaskDefinition     │          │
│  - id (PK)                   │──────────┘
│  - user_id (FK)              │
│  - template_description      │
│  - cron_expression           │
│  - start_date                │
│  - end_date (nullable)       │
│  - is_active                 │
│  - created_at                │
│  - updated_at                │
└──────────────────────────────┘

┌─────────────────────────────┐
│  ReminderSchedule           │
│  - id (PK)                  │
│  - task_id (FK)             │
│  - user_id (FK)             │
│  - due_date                 │
│  - reminder_offsets (JSON)  │
│  - status (enum)            │
│  - created_at               │
│  - updated_at               │
└─────────────────────────────┘

┌─────────────────────────────┐
│  Notification               │
│  - id (PK)                  │
│  - user_id (FK)             │
│  - notification_type (enum) │
│  - task_id (FK)             │
│  - message                  │
│  - delivery_status (enum)   │
│  - delivered_at (nullable)  │
│  - read_at (nullable)       │
│  - retry_count              │
│  - created_at               │
└─────────────────────────────┘

┌─────────────────────────────┐
│  AuditLogEntry              │
│  - id (PK)                  │
│  - event_id (UUID)          │
│  - timestamp                │
│  - user_id (FK)             │
│  - action_type (enum)       │
│  - resource_type            │
│  - resource_id              │
│  - before_state (JSON)      │
│  - after_state (JSON)       │
│  - ip_address               │
│  - user_agent               │
└─────────────────────────────┘
```

---

## Entity Definitions

### 1. RecurringTaskDefinition

**Purpose**: Stores templates for automatically creating recurring tasks on a schedule.

**Table Name**: `recurring_task_definitions`

**Schema**:
```python
from sqlmodel import SQLModel, Field
from datetime import datetime
from typing import Optional

class RecurringTaskDefinition(SQLModel, table=True):
    __tablename__ = "recurring_task_definitions"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    template_description: str = Field(max_length=500)
    cron_expression: str = Field(max_length=100)  # e.g., "0 9 * * *" for daily at 9 AM
    start_date: datetime
    end_date: Optional[datetime] = None
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

**Indexes**:
- `user_id` (for querying user's recurring tasks)
- `is_active` (for filtering active definitions)
- Composite index on `(user_id, is_active)` for efficient queries

**Constraints**:
- `template_description` must not be empty
- `cron_expression` must be valid cron syntax
- `start_date` must be in the future or present
- `end_date` must be after `start_date` if provided

**Relationships**:
- Belongs to User (user_id → users.id)
- Has many Tasks (via recurring_definition_id)

---

### 2. Task (Extended)

**Purpose**: Existing Task entity extended with new fields for Phase V features.

**Table Name**: `tasks` (existing)

**New Fields**:
```python
class Task(SQLModel, table=True):
    # ... existing fields (id, user_id, description, is_complete) ...

    # NEW FIELDS (Phase V)
    due_date: Optional[datetime] = None  # For reminders
    recurring_definition_id: Optional[int] = Field(
        default=None,
        foreign_key="recurring_task_definitions.id"
    )
```

**Migration Strategy**:
- Add columns with `ALTER TABLE tasks ADD COLUMN ...`
- Both columns are nullable (backward compatible)
- Existing tasks will have NULL values for new fields

---

### 3. ReminderSchedule

**Purpose**: Stores reminder schedules for tasks with due dates.

**Table Name**: `reminder_schedules`

**Schema**:
```python
from enum import Enum

class ReminderStatus(str, Enum):
    PENDING = "pending"
    SENT = "sent"
    FAILED = "failed"
    CANCELLED = "cancelled"

class ReminderSchedule(SQLModel, table=True):
    __tablename__ = "reminder_schedules"

    id: Optional[int] = Field(default=None, primary_key=True)
    task_id: int = Field(foreign_key="tasks.id", index=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    due_date: datetime
    reminder_offsets: str = Field(max_length=200)  # JSON array: ["1h", "1d"]
    status: ReminderStatus = Field(default=ReminderStatus.PENDING)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

**Indexes**:
- `task_id` (for querying reminders by task)
- `user_id` (for querying user's reminders)
- `status` (for filtering pending reminders)
- Composite index on `(status, due_date)` for efficient reminder processing

**Constraints**:
- `due_date` must be in the future when created
- `reminder_offsets` must be valid JSON array

**Relationships**:
- Belongs to Task (task_id → tasks.id)
- Belongs to User (user_id → users.id)

---

### 4. Notification

**Purpose**: Stores notifications to be delivered to users.

**Table Name**: `notifications`

**Schema**:
```python
class NotificationType(str, Enum):
    REMINDER = "reminder"
    OVERDUE = "overdue"
    SYSTEM = "system"

class DeliveryStatus(str, Enum):
    PENDING = "pending"
    SENT = "sent"
    FAILED = "failed"
    READ = "read"

class Notification(SQLModel, table=True):
    __tablename__ = "notifications"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    notification_type: NotificationType
    task_id: Optional[int] = Field(default=None, foreign_key="tasks.id")
    message: str = Field(max_length=1000)
    delivery_status: DeliveryStatus = Field(default=DeliveryStatus.PENDING)
    delivered_at: Optional[datetime] = None
    read_at: Optional[datetime] = None
    retry_count: int = Field(default=0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

**Indexes**:
- `user_id` (for querying user's notifications)
- `delivery_status` (for filtering pending notifications)
- `created_at` (for sorting by recency)
- Composite index on `(user_id, delivery_status)` for efficient queries

**Constraints**:
- `message` must not be empty
- `retry_count` must be >= 0
- `delivered_at` must be set when status is SENT
- `read_at` must be after `delivered_at` if set

**Relationships**:
- Belongs to User (user_id → users.id)
- Optionally belongs to Task (task_id → tasks.id)

---

### 5. AuditLogEntry

**Purpose**: Immutable audit trail of all task operations.

**Table Name**: `audit_log_entries`

**Schema**:
```python
class ActionType(str, Enum):
    CREATE = "create"
    READ = "read"
    UPDATE = "update"
    DELETE = "delete"
    COMPLETE = "complete"

class AuditLogEntry(SQLModel, table=True):
    __tablename__ = "audit_log_entries"

    id: Optional[int] = Field(default=None, primary_key=True)
    event_id: str = Field(max_length=36, unique=True)  # UUID from Kafka event
    timestamp: datetime = Field(index=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    action_type: ActionType = Field(index=True)
    resource_type: str = Field(max_length=50, default="task")
    resource_id: int
    before_state: Optional[str] = None  # JSON
    after_state: Optional[str] = None   # JSON
    ip_address: Optional[str] = Field(max_length=45)  # IPv6 max length
    user_agent: Optional[str] = Field(max_length=500)
```

**Indexes**:
- `event_id` (unique, for deduplication)
- `timestamp` (for time-range queries)
- `user_id` (for querying user's audit logs)
- `action_type` (for filtering by action)
- Composite index on `(user_id, timestamp)` for efficient user audit queries
- Composite index on `(resource_type, resource_id)` for resource audit trail

**Constraints**:
- `event_id` must be unique (prevents duplicate audit entries)
- `timestamp` must be in the past or present
- Audit log entries are **immutable** (no UPDATE or DELETE operations allowed)

**Immutability Enforcement**:
- Database trigger to prevent UPDATE/DELETE
- Application-level validation to reject modifications
- Retention policy handles deletion after 90 days

**Relationships**:
- Belongs to User (user_id → users.id)
- References Task (resource_id when resource_type = "task")

---

## Database Migrations

### Migration 001: Recurring Task Definitions

```sql
-- Create recurring_task_definitions table
CREATE TABLE recurring_task_definitions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    template_description VARCHAR(500) NOT NULL,
    cron_expression VARCHAR(100) NOT NULL,
    start_date TIMESTAMP NOT NULL,
    end_date TIMESTAMP,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    CONSTRAINT check_end_date_after_start CHECK (end_date IS NULL OR end_date > start_date)
);

-- Create indexes
CREATE INDEX idx_recurring_task_definitions_user_id ON recurring_task_definitions(user_id);
CREATE INDEX idx_recurring_task_definitions_is_active ON recurring_task_definitions(is_active);
CREATE INDEX idx_recurring_task_definitions_user_active ON recurring_task_definitions(user_id, is_active);
```

### Migration 002: Extend Tasks Table

```sql
-- Add new columns to tasks table
ALTER TABLE tasks ADD COLUMN due_date TIMESTAMP;
ALTER TABLE tasks ADD COLUMN recurring_definition_id INTEGER REFERENCES recurring_task_definitions(id) ON DELETE SET NULL;

-- Create index for recurring tasks
CREATE INDEX idx_tasks_recurring_definition_id ON tasks(recurring_definition_id);
```

### Migration 003: Reminder Schedules

```sql
-- Create reminder_schedules table
CREATE TABLE reminder_schedules (
    id SERIAL PRIMARY KEY,
    task_id INTEGER NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    due_date TIMESTAMP NOT NULL,
    reminder_offsets VARCHAR(200) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    CONSTRAINT check_status CHECK (status IN ('pending', 'sent', 'failed', 'cancelled'))
);

-- Create indexes
CREATE INDEX idx_reminder_schedules_task_id ON reminder_schedules(task_id);
CREATE INDEX idx_reminder_schedules_user_id ON reminder_schedules(user_id);
CREATE INDEX idx_reminder_schedules_status ON reminder_schedules(status);
CREATE INDEX idx_reminder_schedules_status_due_date ON reminder_schedules(status, due_date);
```

### Migration 004: Notifications

```sql
-- Create notifications table
CREATE TABLE notifications (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    notification_type VARCHAR(20) NOT NULL,
    task_id INTEGER REFERENCES tasks(id) ON DELETE SET NULL,
    message VARCHAR(1000) NOT NULL,
    delivery_status VARCHAR(20) NOT NULL DEFAULT 'pending',
    delivered_at TIMESTAMP,
    read_at TIMESTAMP,
    retry_count INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    CONSTRAINT check_notification_type CHECK (notification_type IN ('reminder', 'overdue', 'system')),
    CONSTRAINT check_delivery_status CHECK (delivery_status IN ('pending', 'sent', 'failed', 'read')),
    CONSTRAINT check_retry_count CHECK (retry_count >= 0)
);

-- Create indexes
CREATE INDEX idx_notifications_user_id ON notifications(user_id);
CREATE INDEX idx_notifications_delivery_status ON notifications(delivery_status);
CREATE INDEX idx_notifications_created_at ON notifications(created_at);
CREATE INDEX idx_notifications_user_status ON notifications(user_id, delivery_status);
```

### Migration 005: Audit Log Entries

```sql
-- Create audit_log_entries table
CREATE TABLE audit_log_entries (
    id SERIAL PRIMARY KEY,
    event_id VARCHAR(36) NOT NULL UNIQUE,
    timestamp TIMESTAMP NOT NULL,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    action_type VARCHAR(20) NOT NULL,
    resource_type VARCHAR(50) NOT NULL DEFAULT 'task',
    resource_id INTEGER NOT NULL,
    before_state TEXT,
    after_state TEXT,
    ip_address VARCHAR(45),
    user_agent VARCHAR(500),
    CONSTRAINT check_action_type CHECK (action_type IN ('create', 'read', 'update', 'delete', 'complete'))
);

-- Create indexes
CREATE INDEX idx_audit_log_entries_event_id ON audit_log_entries(event_id);
CREATE INDEX idx_audit_log_entries_timestamp ON audit_log_entries(timestamp);
CREATE INDEX idx_audit_log_entries_user_id ON audit_log_entries(user_id);
CREATE INDEX idx_audit_log_entries_action_type ON audit_log_entries(action_type);
CREATE INDEX idx_audit_log_entries_user_timestamp ON audit_log_entries(user_id, timestamp);
CREATE INDEX idx_audit_log_entries_resource ON audit_log_entries(resource_type, resource_id);

-- Create trigger to prevent updates/deletes (immutability)
CREATE OR REPLACE FUNCTION prevent_audit_log_modification()
RETURNS TRIGGER AS $$
BEGIN
    RAISE EXCEPTION 'Audit log entries are immutable and cannot be modified or deleted';
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_prevent_audit_log_update
BEFORE UPDATE ON audit_log_entries
FOR EACH ROW EXECUTE FUNCTION prevent_audit_log_modification();

CREATE TRIGGER trigger_prevent_audit_log_delete
BEFORE DELETE ON audit_log_entries
FOR EACH ROW EXECUTE FUNCTION prevent_audit_log_modification();
```

---

## Data Validation Rules

### RecurringTaskDefinition
- `template_description`: 1-500 characters
- `cron_expression`: Valid cron syntax (validated by APScheduler)
- `start_date`: Must be >= current date
- `end_date`: Must be > start_date if provided

### ReminderSchedule
- `due_date`: Must be in the future when created
- `reminder_offsets`: Valid JSON array of time offsets (e.g., ["1h", "1d"])

### Notification
- `message`: 1-1000 characters
- `retry_count`: 0-5 (max 5 retries)

### AuditLogEntry
- `event_id`: Valid UUID v4
- `timestamp`: Must be <= current time
- `before_state` and `after_state`: Valid JSON or NULL

---

## Data Retention Policies

### Notifications
- **Retention**: 30 days
- **Cleanup**: Automated job deletes notifications older than 30 days with status = 'read' or 'sent'

### Audit Log Entries
- **Retention**: 90 days (per FR-028)
- **Cleanup**: Automated job archives/deletes entries older than 90 days
- **Archival**: Optional export to cold storage before deletion

### Reminder Schedules
- **Retention**: Indefinite (small data volume)
- **Cleanup**: Delete when associated task is deleted (CASCADE)

### Recurring Task Definitions
- **Retention**: Indefinite (user-managed)
- **Soft Delete**: Set `is_active = false` instead of hard delete

---

**Data Model Status**: ✅ Complete
**Next**: Create API contracts and event schemas in contracts/ directory
