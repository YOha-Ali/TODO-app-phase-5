# Reminder Service

Microservice for managing reminder schedules for tasks with due dates. Automatically schedules reminders and publishes events when reminders are triggered.

## Overview

The Reminder Service is part of Phase V of the Todo application. It provides:

- **Automatic Reminder Scheduling**: Listens to task events and schedules reminders for tasks with due dates
- **Reminder Triggering**: Uses APScheduler to trigger reminders at the scheduled time
- **Event Publishing**: Publishes `reminder.triggered` events to Kafka for notification delivery
- **Reminder Management**: Handles task updates, completions, and deletions

## Features

- ✅ Automatic reminder scheduling when tasks are created with due dates
- ✅ Reminder rescheduling when task due dates change
- ✅ Reminder cancellation when tasks are completed or deleted
- ✅ Configurable reminder offset (default: 1 hour before due date)
- ✅ Event-driven architecture via Kafka/Dapr pubsub
- ✅ Health check endpoints for Kubernetes probes
- ✅ PostgreSQL persistence for reminders and jobs

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Reminder Service                          │
│                                                               │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │   FastAPI    │───▶│  APScheduler │───▶│ Dapr Client  │  │
│  │ Event Handler│    │  (Date Jobs) │    │ (Pubsub)     │  │
│  │              │    │              │    │              │  │
│  └──────────────┘    └──────────────┘    └──────────────┘  │
│         │                    │                    │          │
│         ▼                    ▼                    ▼          │
│  ┌──────────────────────────────────────────────────────┐  │
│  │            PostgreSQL Database                        │  │
│  │  - reminder_schedules table                           │  │
│  │  - apscheduler_jobs table (job store)                 │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │   Dapr Sidecar   │
                    └──────────────────┘
                              │
                ┌─────────────┴─────────────┐
                ▼                           ▼
        ┌──────────────┐          ┌──────────────┐
        │    Kafka     │          │ Notification │
        │ (reminder.   │          │   Service    │
        │  triggered)  │          │              │
        └──────────────┘          └──────────────┘
```

## Event Flow

### 1. Task Created with Due Date

```
Backend → Kafka (task.created) → Reminder Service
                                       ↓
                                  Schedule reminder
                                       ↓
                                  Save to database
                                       ↓
                                  Add APScheduler job
```

### 2. Reminder Triggered

```
APScheduler (at reminder_time) → Trigger reminder
                                       ↓
                                  Publish reminder.triggered event
                                       ↓
                                  Kafka → Notification Service
```

### 3. Task Completed/Deleted

```
Backend → Kafka (task.completed/deleted) → Reminder Service
                                                 ↓
                                            Cancel reminder
                                                 ↓
                                            Remove APScheduler job
```

## API Endpoints

### Health Checks

- `GET /health` - Liveness probe
- `GET /health/ready` - Readiness probe
- `GET /health/scheduler` - Scheduler status

### Event Consumption

- `GET /dapr/subscribe` - Dapr pubsub subscription configuration
- `POST /events/task-created` - Handle task.created events
- `POST /events/task-updated` - Handle task.updated events
- `POST /events/task-completed` - Handle task.completed events
- `POST /events/task-deleted` - Handle task.deleted events

## Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `SERVICE_NAME` | Service name | `reminder` |
| `ENVIRONMENT` | Environment | `development` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://...` |
| `DAPR_HTTP_PORT` | Dapr sidecar HTTP port | `3500` |
| `DAPR_GRPC_PORT` | Dapr sidecar gRPC port | `50001` |
| `DAPR_PUBSUB_NAME` | Dapr pubsub component name | `kafka-pubsub` |
| `KAFKA_TOPIC_TASK_CREATED` | Task created topic | `todo.tasks.created` |
| `KAFKA_TOPIC_TASK_UPDATED` | Task updated topic | `todo.tasks.updated` |
| `KAFKA_TOPIC_TASK_COMPLETED` | Task completed topic | `todo.tasks.completed` |
| `KAFKA_TOPIC_TASK_DELETED` | Task deleted topic | `todo.tasks.deleted` |
| `KAFKA_TOPIC_REMINDER_TRIGGERED` | Reminder triggered topic | `todo.reminders.triggered` |
| `DEFAULT_REMINDER_OFFSET_HOURS` | Default reminder offset | `1` |

## Database Schema

### reminder_schedules Table

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER | Primary key |
| `task_id` | INTEGER | Task ID (indexed) |
| `user_id` | INTEGER | User ID (indexed) |
| `due_date` | TIMESTAMP | Task due date |
| `reminder_time` | TIMESTAMP | When to trigger reminder (indexed) |
| `offset_minutes` | INTEGER | Minutes before due date |
| `status` | VARCHAR | scheduled/triggered/cancelled (indexed) |
| `created_at` | TIMESTAMP | Creation timestamp |
| `triggered_at` | TIMESTAMP | When reminder was triggered |

## Development

### Local Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables
export DATABASE_URL="postgresql://user:pass@localhost:5432/todo_db"
export DAPR_HTTP_PORT=3500
export DAPR_GRPC_PORT=50001

# Run with Dapr
dapr run --app-id reminder --app-port 8000 --dapr-http-port 3500 --dapr-grpc-port 50001 -- python main.py
```

### Docker Build

```bash
# Build image
docker build -t todo/reminder:latest .

# Run container
docker run -p 8000:8000 \
  -e DATABASE_URL="postgresql://user:pass@host:5432/todo_db" \
  todo/reminder:latest
```

## Deployment

Deployed as part of the Phase V Helm chart:

```bash
helm install phase5-services \
  k8s-deployment/phase5/helm/phase5-services \
  --values k8s-deployment/phase5/helm/phase5-services/values-oke.yaml
```

## Troubleshooting

### Reminders Not Being Scheduled

**Check event consumption**:
```bash
kubectl logs <pod-name> -c reminder | grep "task.created"
```

**Check database**:
```bash
psql $DATABASE_URL -c "SELECT * FROM reminder_schedules WHERE status='scheduled';"
```

### Reminders Not Being Triggered

**Check scheduler status**:
```bash
curl http://localhost:8000/health/scheduler
```

**Check APScheduler jobs**:
```bash
psql $DATABASE_URL -c "SELECT * FROM apscheduler_jobs;"
```

### Events Not Being Published

**Check Dapr pubsub**:
```bash
kubectl logs <pod-name> -c daprd | grep "reminder.triggered"
```

## License

[Your License Here]

## Maintainers

- Todo Team <team@todo.example.com>
