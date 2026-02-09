# Phase V Event Flows

This document describes all event flows in the Phase V system.

## Event Types

### Task Events

| Event Type | Topic | Publisher | Consumers |
|------------|-------|-----------|-----------|
| `com.todo.tasks.created` | `todo.tasks.created` | Backend | Recurring Tasks, Reminder, Audit |
| `com.todo.tasks.updated` | `todo.tasks.updated` | Backend | Reminder, Audit |
| `com.todo.tasks.completed` | `todo.tasks.completed` | Backend | Reminder, Audit |
| `com.todo.tasks.deleted` | `todo.tasks.deleted` | Backend | Reminder, Audit |

### Reminder Events

| Event Type | Topic | Publisher | Consumers |
|------------|-------|-----------|-----------|
| `com.todo.reminders.triggered` | `todo.reminders.triggered` | Reminder Service | Notification, Audit |

## Flow 1: Task Creation with Due Date

```
┌─────────┐
│  User   │
└────┬────┘
     │ 1. Create task
     ▼
┌─────────────┐
│  Frontend   │
└─────┬───────┘
      │ 2. POST /tasks
      ▼
┌─────────────────────────────────────────────────────────┐
│  Backend (FastAPI)                                       │
│                                                          │
│  ┌──────────────┐    ┌──────────────┐                  │
│  │ Save to DB   │───▶│ Publish Event│                  │
│  │ (tasks table)│    │ (Background) │                  │
│  └──────────────┘    └──────┬───────┘                  │
└─────────────────────────────┼────────────────────────────┘
                              │ 3. task.created event
                              ▼
                    ┌──────────────────┐
                    │  Dapr Sidecar    │
                    └────────┬─────────┘
                             │ 4. Publish to Kafka
                             ▼
                    ┌──────────────────┐
                    │ Kafka/Redpanda   │
                    │ (todo.tasks.     │
                    │  created)        │
                    └────────┬─────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
        ▼                    ▼                    ▼
┌───────────────┐  ┌───────────────┐  ┌───────────────┐
│ Recurring     │  │   Reminder    │  │    Audit      │
│ Tasks Service │  │   Service     │  │   Service     │
└───────┬───────┘  └───────┬───────┘  └───────┬───────┘
        │                  │                  │
        │ 5a. Track        │ 5b. Schedule     │ 5c. Log
        │ if recurring     │ reminder         │ event
        ▼                  ▼                  ▼
┌───────────────┐  ┌───────────────┐  ┌───────────────┐
│ Update        │  │ Create        │  │ Create        │
│ last_run_at   │  │ reminder_     │  │ audit_log_    │
│               │  │ schedules     │  │ entries       │
└───────────────┘  └───────┬───────┘  └───────────────┘
                           │
                           │ 6. Add APScheduler job
                           ▼
                   ┌───────────────┐
                   │ APScheduler   │
                   │ (Date Trigger)│
                   └───────────────┘
```

## Flow 2: Reminder Triggered

```
┌───────────────────────────────────────────────────────┐
│  Reminder Service                                      │
│                                                        │
│  ┌──────────────┐                                     │
│  │ APScheduler  │                                     │
│  │ (at reminder │                                     │
│  │  time)       │                                     │
│  └──────┬───────┘                                     │
│         │ 1. Trigger job                              │
│         ▼                                              │
│  ┌──────────────┐    ┌──────────────┐                │
│  │ Build Event  │───▶│ Publish Event│                │
│  │ (reminder.   │    │ to Kafka     │                │
│  │  triggered)  │    │              │                │
│  └──────────────┘    └──────┬───────┘                │
└─────────────────────────────┼────────────────────────┘
                              │ 2. reminder.triggered
                              ▼
                    ┌──────────────────┐
                    │  Dapr Sidecar    │
                    └────────┬─────────┘
                             │ 3. Publish to Kafka
                             ▼
                    ┌──────────────────┐
                    │ Kafka/Redpanda   │
                    │ (todo.reminders. │
                    │  triggered)      │
                    └────────┬─────────┘
                             │
                    ┌────────┴────────┐
                    │                 │
                    ▼                 ▼
          ┌───────────────┐  ┌───────────────┐
          │ Notification  │  │    Audit      │
          │   Service     │  │   Service     │
          └───────┬───────┘  └───────┬───────┘
                  │                  │
                  │ 4a. Create       │ 4b. Log
                  │ notification     │ event
                  ▼                  ▼
          ┌───────────────┐  ┌───────────────┐
          │ Create        │  │ Create        │
          │ notifications │  │ audit_log_    │
          │ record        │  │ entries       │
          └───────┬───────┘  └───────────────┘
                  │
                  │ 5. Deliver notification
                  ▼
          ┌───────────────┐
          │ In-App Channel│
          │ (Store in DB) │
          └───────┬───────┘
                  │
                  │ 6. User polls API
                  ▼
          ┌───────────────┐
          │  Frontend     │
          │ GET /         │
          │ notifications │
          └───────┬───────┘
                  │
                  ▼
          ┌───────────────┐
          │     User      │
          │ (sees         │
          │  notification)│
          └───────────────┘
```

## Flow 3: Recurring Task Execution

```
┌───────────────────────────────────────────────────────┐
│  Recurring Tasks Service                               │
│                                                        │
│  ┌──────────────┐                                     │
│  │ APScheduler  │                                     │
│  │ (cron: 0 9   │                                     │
│  │  * * 1-5)    │                                     │
│  └──────┬───────┘                                     │
│         │ 1. Trigger job (9 AM weekdays)              │
│         ▼                                              │
│  ┌──────────────┐    ┌──────────────┐                │
│  │ Build Task   │───▶│ Dapr Service │                │
│  │ Instance     │    │ Invocation   │                │
│  │              │    │              │                │
│  └──────────────┘    └──────┬───────┘                │
└─────────────────────────────┼────────────────────────┘
                              │ 2. Call todo-backend
                              ▼
                    ┌──────────────────┐
                    │  Dapr Sidecar    │
                    └────────┬─────────┘
                             │ 3. Service invocation
                             ▼
┌─────────────────────────────────────────────────────────┐
│  Backend (FastAPI)                                       │
│                                                          │
│  ┌──────────────┐    ┌──────────────┐                  │
│  │ Create Task  │───▶│ Publish Event│                  │
│  │ (with        │    │ (task.created│                  │
│  │  recurring_  │    │  with        │                  │
│  │  definition_ │    │  recurring_  │                  │
│  │  id)         │    │  definition_ │                  │
│  │              │    │  id)         │                  │
│  └──────────────┘    └──────┬───────┘                  │
└─────────────────────────────┼────────────────────────────┘
                              │ 4. Event flow continues
                              ▼
                    (Same as Flow 1: Task Creation)
```

## Flow 4: Task Update (Due Date Changed)

```
┌─────────┐
│  User   │
└────┬────┘
     │ 1. Update task due date
     ▼
┌─────────────┐
│  Frontend   │
└─────┬───────┘
      │ 2. PUT /tasks/{id}
      ▼
┌─────────────────────────────────────────────────────────┐
│  Backend (FastAPI)                                       │
│                                                          │
│  ┌──────────────┐    ┌──────────────┐                  │
│  │ Update DB    │───▶│ Publish Event│                  │
│  │ (compute     │    │ (task.updated│                  │
│  │  changes)    │    │  with changes│                  │
│  │              │    │  dict)       │                  │
│  └──────────────┘    └──────┬───────┘                  │
└─────────────────────────────┼────────────────────────────┘
                              │ 3. task.updated event
                              ▼
                    ┌──────────────────┐
                    │ Kafka/Redpanda   │
                    │ (todo.tasks.     │
                    │  updated)        │
                    └────────┬─────────┘
                             │
                    ┌────────┴────────┐
                    │                 │
                    ▼                 ▼
          ┌───────────────┐  ┌───────────────┐
          │   Reminder    │  │    Audit      │
          │   Service     │  │   Service     │
          └───────┬───────┘  └───────┬───────┘
                  │                  │
                  │ 4a. Check if     │ 4b. Log
                  │ due_date changed │ event
                  ▼                  ▼
          ┌───────────────┐  ┌───────────────┐
          │ If due_date   │  │ Create        │
          │ changed:      │  │ audit_log_    │
          │ - Update      │  │ entries       │
          │   reminder_   │  │ (with changes)│
          │   schedules   │  │               │
          │ - Reschedule  │  └──────────────┘
          │   APScheduler │
          │   job         │
          └───────────────┘
```

## Flow 5: Task Completion

```
┌─────────┐
│  User   │
└────┬────┘
     │ 1. Mark task complete
     ▼
┌─────────────┐
│  Frontend   │
└─────┬───────┘
      │ 2. PATCH /tasks/{id}/complete
      ▼
┌─────────────────────────────────────────────────────────┐
│  Backend (FastAPI)                                       │
│                                                          │
│  ┌──────────────┐    ┌──────────────┐                  │
│  │ Update DB    │───▶│ Publish Event│                  │
│  │ (is_complete │    │ (task.       │                  │
│  │  = true)     │    │  completed)  │                  │
│  └──────────────┘    └──────┬───────┘                  │
└─────────────────────────────┼────────────────────────────┘
                              │ 3. task.completed event
                              ▼
                    ┌──────────────────┐
                    │ Kafka/Redpanda   │
                    │ (todo.tasks.     │
                    │  completed)      │
                    └────────┬─────────┘
                             │
                    ┌────────┴────────┐
                    │                 │
                    ▼                 ▼
          ┌───────────────┐  ┌───────────────┐
          │   Reminder    │  │    Audit      │
          │   Service     │  │   Service     │
          └───────┬───────┘  └───────┬───────┘
                  │                  │
                  │ 4a. Cancel       │ 4b. Log
                  │ scheduled        │ event
                  │ reminder         │
                  ▼                  ▼
          ┌───────────────┐  ┌───────────────┐
          │ Update        │  │ Create        │
          │ reminder_     │  │ audit_log_    │
          │ schedules     │  │ entries       │
          │ (status =     │  │               │
          │  cancelled)   │  └───────────────┘
          │               │
          │ Remove        │
          │ APScheduler   │
          │ job           │
          └───────────────┘
```

## Flow 6: Task Deletion

```
┌─────────┐
│  User   │
└────┬────┘
     │ 1. Delete task
     ▼
┌─────────────┐
│  Frontend   │
└─────┬───────┘
      │ 2. DELETE /tasks/{id}
      ▼
┌─────────────────────────────────────────────────────────┐
│  Backend (FastAPI)                                       │
│                                                          │
│  ┌──────────────┐    ┌──────────────┐                  │
│  │ Delete from  │───▶│ Publish Event│                  │
│  │ DB           │    │ (task.deleted│                  │
│  │              │    │              │                  │
│  └──────────────┘    └──────┬───────┘                  │
└─────────────────────────────┼────────────────────────────┘
                              │ 3. task.deleted event
                              ▼
                    ┌──────────────────┐
                    │ Kafka/Redpanda   │
                    │ (todo.tasks.     │
                    │  deleted)        │
                    └────────┬─────────┘
                             │
                    ┌────────┴────────┐
                    │                 │
                    ▼                 ▼
          ┌───────────────┐  ┌───────────────┐
          │   Reminder    │  │    Audit      │
          │   Service     │  │   Service     │
          └───────┬───────┘  └───────┬───────┘
                  │                  │
                  │ 4a. Cancel       │ 4b. Log
                  │ scheduled        │ event
                  │ reminder         │
                  ▼                  ▼
          ┌───────────────┐  ┌───────────────┐
          │ Update        │  │ Create        │
          │ reminder_     │  │ audit_log_    │
          │ schedules     │  │ entries       │
          │ (status =     │  │               │
          │  cancelled)   │  └───────────────┘
          │               │
          │ Remove        │
          │ APScheduler   │
          │ job           │
          └───────────────┘
```

## Event Schema Example

### task.created Event

```json
{
  "specversion": "1.0",
  "type": "com.todo.tasks.created",
  "source": "todo-backend",
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "time": "2026-02-09T10:30:00Z",
  "datacontenttype": "application/json",
  "subject": "tasks/123",
  "data": {
    "task_id": 123,
    "user_id": 456,
    "description": "Buy groceries",
    "is_complete": false,
    "due_date": "2026-02-10T18:00:00Z",
    "recurring_definition_id": null,
    "created_at": "2026-02-09T10:30:00Z"
  }
}
```

### reminder.triggered Event

```json
{
  "specversion": "1.0",
  "type": "com.todo.reminders.triggered",
  "source": "reminder-service",
  "id": "f6a7b8c9-d0e1-2345-f012-345678901235",
  "time": "2026-02-10T17:00:00Z",
  "datacontenttype": "application/json",
  "subject": "reminders/789",
  "data": {
    "reminder_id": 789,
    "task_id": 123,
    "user_id": 456,
    "task_description": "Buy groceries",
    "due_date": "2026-02-10T18:00:00Z",
    "reminder_type": "upcoming"
  }
}
```

## Event Ordering

- Events for the same task use `task_id` as Kafka partition key
- Kafka guarantees ordering within a partition
- Consumers process events in order for each task

## Idempotency

- All consumers use `event_id` (CloudEvent ID) for idempotency
- Duplicate events are detected and skipped
- Audit service uses `event_id` as unique constraint

## Error Handling

- Event publishing failures are logged but don't block operations
- Consumers use fire-and-forget semantics
- Failed events are logged for manual investigation
- No automatic retries (to avoid duplicate processing)
