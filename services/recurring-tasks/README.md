# Recurring Tasks Service

Microservice for managing recurring task definitions and automatically creating task instances based on cron schedules.

## Overview

The Recurring Tasks Service is part of Phase V of the Todo application. It provides:

- **Recurring Task Management**: Create, read, update, and delete recurring task definitions
- **Automatic Task Creation**: Uses APScheduler to automatically create task instances based on cron expressions
- **Event Consumption**: Listens to `task.created` events to track when recurring tasks are executed
- **Distributed Scheduling**: Uses PostgreSQL job store for persistence across restarts

## Features

- ✅ RESTful API for managing recurring task definitions
- ✅ Cron-based scheduling with APScheduler
- ✅ Dapr service invocation to create tasks in the backend
- ✅ Kafka event consumption via Dapr pubsub
- ✅ Health check endpoints for Kubernetes probes
- ✅ PostgreSQL persistence for jobs and definitions
- ✅ Distributed-safe scheduling (prevents duplicate execution)

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                  Recurring Tasks Service                     │
│                                                               │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │   FastAPI    │───▶│  APScheduler │───▶│ Dapr Client  │  │
│  │   REST API   │    │  (Cron Jobs) │    │ (Service     │  │
│  │              │    │              │    │  Invocation) │  │
│  └──────────────┘    └──────────────┘    └──────────────┘  │
│         │                    │                    │          │
│         ▼                    ▼                    ▼          │
│  ┌──────────────────────────────────────────────────────┐  │
│  │            PostgreSQL Database                        │  │
│  │  - recurring_task_definitions table                   │  │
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
        │ Todo Backend │          │    Kafka     │
        │  (Create     │          │ (task.created│
        │   Tasks)     │          │   events)    │
        └──────────────┘          └──────────────┘
```

## API Endpoints

### Recurring Task Management

- `POST /recurring-tasks` - Create a new recurring task definition
- `GET /recurring-tasks` - List recurring task definitions (with filters)
- `GET /recurring-tasks/{id}` - Get a specific recurring task definition
- `PUT /recurring-tasks/{id}` - Update a recurring task definition
- `DELETE /recurring-tasks/{id}` - Delete a recurring task definition

### Health Checks

- `GET /health` - Liveness probe (is service alive?)
- `GET /health/ready` - Readiness probe (is service ready to accept traffic?)
- `GET /health/scheduler` - Scheduler status and job list

### Event Consumption

- `GET /dapr/subscribe` - Dapr pubsub subscription configuration
- `POST /events/task-created` - Handle task.created events from Kafka

## Configuration

Configuration is loaded from environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `SERVICE_NAME` | Service name | `recurring-tasks` |
| `ENVIRONMENT` | Environment (development/production) | `development` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://...` |
| `DAPR_HTTP_PORT` | Dapr sidecar HTTP port | `3500` |
| `DAPR_GRPC_PORT` | Dapr sidecar gRPC port | `50001` |
| `DAPR_PUBSUB_NAME` | Dapr pubsub component name | `kafka-pubsub` |
| `DAPR_STATESTORE_NAME` | Dapr state store component name | `statestore` |
| `KAFKA_TOPIC_TASK_CREATED` | Kafka topic for task.created events | `todo.tasks.created` |
| `SCHEDULER_TIMEZONE` | Scheduler timezone | `UTC` |
| `SCHEDULER_MISFIRE_GRACE_TIME` | Misfire grace time (seconds) | `300` |

## Usage Examples

### Create a Recurring Task

```bash
curl -X POST http://localhost:8001/recurring-tasks \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 123,
    "description": "Daily standup meeting",
    "cron_expression": "0 9 * * 1-5",
    "is_active": true
  }'
```

**Cron Expression Examples**:
- `0 9 * * *` - Every day at 9:00 AM
- `0 9 * * 1-5` - Every weekday at 9:00 AM
- `0 */2 * * *` - Every 2 hours
- `0 0 1 * *` - First day of every month at midnight
- `0 0 * * 0` - Every Sunday at midnight

### List Recurring Tasks

```bash
# List all recurring tasks
curl http://localhost:8001/recurring-tasks

# List recurring tasks for a specific user
curl http://localhost:8001/recurring-tasks?user_id=123

# List only active recurring tasks
curl http://localhost:8001/recurring-tasks?is_active=true
```

### Update a Recurring Task

```bash
curl -X PUT http://localhost:8001/recurring-tasks/1 \
  -H "Content-Type: application/json" \
  -d '{
    "cron_expression": "0 10 * * 1-5",
    "is_active": true
  }'
```

### Delete a Recurring Task

```bash
curl -X DELETE http://localhost:8001/recurring-tasks/1
```

### Check Scheduler Status

```bash
curl http://localhost:8001/health/scheduler
```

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
dapr run --app-id recurring-tasks --app-port 8000 --dapr-http-port 3500 --dapr-grpc-port 50001 -- python main.py
```

### Docker Build

```bash
# Build image
docker build -t todo/recurring-tasks:latest .

# Run container
docker run -p 8000:8000 \
  -e DATABASE_URL="postgresql://user:pass@host:5432/todo_db" \
  todo/recurring-tasks:latest
```

### Testing

```bash
# Run tests (when implemented)
pytest tests/

# Test health endpoint
curl http://localhost:8000/health

# Test readiness endpoint
curl http://localhost:8000/health/ready
```

## Deployment

### Kubernetes with Helm

The service is deployed as part of the Phase V Helm chart:

```bash
helm install phase5-services \
  k8s-deployment/phase5/helm/phase5-services \
  --values k8s-deployment/phase5/helm/phase5-services/values-oke.yaml
```

### Dapr Configuration

Required Dapr components:
- `kafka-pubsub` - Kafka pubsub component for event consumption
- `statestore` - PostgreSQL state store (optional, for future use)
- `kubernetes-secrets` - Kubernetes secrets for credentials

### Resource Requirements

**Development (Minikube)**:
- CPU: 100m (request), 200m (limit)
- Memory: 128 MB (request), 256 MB (limit)

**Production (Oracle OKE)**:
- CPU: 200m (request), 250m (limit)
- Memory: 256 MB (request), 512 MB (limit)

## How It Works

### 1. Recurring Task Creation

When a user creates a recurring task definition via the API:

1. Definition is saved to `recurring_task_definitions` table
2. APScheduler job is created with the cron expression
3. Job is persisted to `apscheduler_jobs` table (PostgreSQL job store)
4. Next run time is calculated and stored

### 2. Automatic Task Creation

When a scheduled job triggers:

1. APScheduler calls `_create_task_instance()` method
2. Method creates a `TaskInstance` object with task data
3. Dapr service invocation calls `todo-backend` service to create the task
4. Backend creates the task and publishes `task.created` event to Kafka

### 3. Event Consumption

When a `task.created` event is received:

1. Dapr delivers event to `/events/task-created` endpoint
2. Service checks if task has `recurring_definition_id`
3. If yes, updates `last_run_at` timestamp for that definition
4. This provides tracking of when recurring tasks were last executed

### 4. Scheduler Persistence

APScheduler uses PostgreSQL job store:
- Jobs survive service restarts
- On startup, `sync_jobs_from_database()` restores all active jobs
- Distributed-safe: prevents duplicate execution across replicas

## Troubleshooting

### Jobs Not Executing

**Check scheduler status**:
```bash
curl http://localhost:8000/health/scheduler
```

**Check logs**:
```bash
kubectl logs <pod-name> -c recurring-tasks
```

**Common causes**:
- Scheduler not started (check startup logs)
- Invalid cron expression
- Database connection issues
- Dapr sidecar not running

### Tasks Not Being Created

**Check Dapr service invocation**:
```bash
kubectl logs <pod-name> -c daprd | grep "todo-backend"
```

**Common causes**:
- Backend service not accessible via Dapr
- Backend API endpoint changed
- Authentication/authorization issues

### Events Not Being Consumed

**Check Dapr subscription**:
```bash
curl http://localhost:8000/dapr/subscribe
```

**Check Kafka connectivity**:
```bash
kubectl logs <pod-name> -c daprd | grep kafka
```

**Common causes**:
- Kafka connection issues
- Topic doesn't exist
- Dapr pubsub component not configured

## Monitoring

### Metrics

The service exposes Dapr metrics on port 9090 (when enabled):
- Request count
- Request duration
- Error rate

### Logs

Structured JSON logs include:
- Timestamp
- Log level
- Service name
- Message
- Context (job ID, definition ID, etc.)

### Alerts

Recommended alerts:
- Scheduler stopped (check `/health/scheduler`)
- High error rate in task creation
- Database connection failures
- Kafka consumption lag

## Future Enhancements

- [ ] Add support for one-time scheduled tasks (run once at specific time)
- [ ] Add support for task templates with variables
- [ ] Add retry logic for failed task creation
- [ ] Add metrics for job execution success/failure rates
- [ ] Add UI for managing recurring tasks
- [ ] Add support for pausing/resuming recurring tasks
- [ ] Add support for task dependencies (run task B after task A completes)

## References

- [APScheduler Documentation](https://apscheduler.readthedocs.io/)
- [Cron Expression Guide](https://crontab.guru/)
- [Dapr Service Invocation](https://docs.dapr.io/developing-applications/building-blocks/service-invocation/)
- [Dapr Pubsub](https://docs.dapr.io/developing-applications/building-blocks/pubsub/)

## License

[Your License Here]

## Maintainers

- Todo Team <team@todo.example.com>
