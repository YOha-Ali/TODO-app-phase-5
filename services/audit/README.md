# Audit Service

Microservice for managing immutable audit logs for all task operations. Provides complete audit trail and compliance reporting.

## Overview

The Audit Service is part of Phase V of the Todo application. It provides:

- **Immutable Audit Logs**: All task operations are logged and cannot be modified or deleted
- **Complete Audit Trail**: Track who did what, when, and what changed
- **Compliance Reporting**: Query audit logs for compliance and security audits
- **Event-Driven**: Automatically logs all task events from Kafka
- **Idempotent**: Duplicate events are ignored (using event_id)

## Features

- ✅ Immutable audit log entries (enforced by database triggers)
- ✅ Automatic logging of all task events (created/updated/completed/deleted)
- ✅ Idempotent event processing (duplicate events ignored)
- ✅ Rich query API with filters (task, user, action, date range)
- ✅ Task history tracking (complete timeline of changes)
- ✅ User activity tracking (what users have done)
- ✅ Audit statistics and reporting
- ✅ 90-day retention policy (configurable)
- ✅ Health check endpoints for Kubernetes probes

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Audit Service                             │
│                                                               │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │   FastAPI    │───▶│   Consumer   │───▶│  PostgreSQL  │  │
│  │ Event Handler│    │  (Idempotent)│    │ (audit_log_  │  │
│  │              │    │              │    │  entries)    │  │
│  └──────────────┘    └──────────────┘    └──────────────┘  │
│         │                                         │          │
│         ▼                                         ▼          │
│  ┌──────────────┐                      ┌──────────────┐    │
│  │  Query API   │─────────────────────▶│  Immutable   │    │
│  │  (Read-Only) │                      │  Audit Logs  │    │
│  └──────────────┘                      └──────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

## API Endpoints

### Audit Log Query

- `GET /audit-logs` - List audit logs with filters
  - Query params: `task_id`, `user_id`, `action`, `start_date`, `end_date`, `limit`, `offset`
- `GET /audit-logs/{id}` - Get a specific audit log entry
- `GET /audit-logs/task/{task_id}/history` - Get complete history for a task
- `GET /audit-logs/user/{user_id}/activity` - Get recent activity for a user
- `GET /audit-logs/stats` - Get audit log statistics

### Health Checks

- `GET /health` - Liveness probe
- `GET /health/ready` - Readiness probe

### Event Consumption

- `GET /dapr/subscribe` - Dapr pubsub subscription configuration
- `POST /events/task-created` - Handle task.created events
- `POST /events/task-updated` - Handle task.updated events
- `POST /events/task-completed` - Handle task.completed events
- `POST /events/task-deleted` - Handle task.deleted events

## Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `SERVICE_NAME` | Service name | `audit` |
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
| `AUDIT_RETENTION_DAYS` | Audit log retention | `90` |
| `ENABLE_AUDIT_LOG_CLEANUP` | Enable automatic cleanup | `false` |

## Database Schema

### audit_log_entries Table

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER | Primary key |
| `event_id` | VARCHAR | CloudEvent ID (unique, indexed) |
| `event_type` | VARCHAR | Event type (indexed) |
| `event_source` | VARCHAR | Event source |
| `event_time` | TIMESTAMP | Event timestamp (indexed) |
| `task_id` | INTEGER | Task ID (indexed) |
| `user_id` | INTEGER | User ID (indexed) |
| `action` | VARCHAR | Action (created/updated/completed/deleted, indexed) |
| `event_data` | JSON | Full event data |
| `created_at` | TIMESTAMP | Audit log creation timestamp (indexed) |
| `ip_address` | VARCHAR | User IP address (optional) |
| `user_agent` | VARCHAR | User agent (optional) |

**Immutability**: Database triggers prevent UPDATE and DELETE operations on this table.

## Usage Examples

### Query Audit Logs

```bash
# Get all audit logs for a task
curl http://localhost:8004/audit-logs?task_id=123

# Get audit logs for a user
curl http://localhost:8004/audit-logs?user_id=456

# Get audit logs for a specific action
curl http://localhost:8004/audit-logs?action=updated

# Get audit logs within date range
curl "http://localhost:8004/audit-logs?start_date=2026-02-01T00:00:00Z&end_date=2026-02-09T23:59:59Z"

# Get paginated results
curl "http://localhost:8004/audit-logs?limit=50&offset=100"
```

### Get Task History

```bash
# Get complete audit trail for a task
curl http://localhost:8004/audit-logs/task/123/history
```

Response shows complete timeline:
```json
[
  {
    "id": 1,
    "action": "created",
    "event_time": "2026-02-09T10:00:00Z",
    "event_data": {"description": "Buy groceries", "is_complete": false}
  },
  {
    "id": 2,
    "action": "updated",
    "event_time": "2026-02-09T11:00:00Z",
    "event_data": {"changes": {"description": {"old": "Buy groceries", "new": "Buy groceries and cook"}}}
  },
  {
    "id": 3,
    "action": "completed",
    "event_time": "2026-02-09T12:00:00Z",
    "event_data": {"is_complete": true}
  }
]
```

### Get User Activity

```bash
# Get user activity for last 7 days
curl http://localhost:8004/audit-logs/user/456/activity

# Get user activity for last 30 days
curl http://localhost:8004/audit-logs/user/456/activity?days=30
```

### Get Audit Statistics

```bash
# Get statistics for last 30 days
curl http://localhost:8004/audit-logs/stats

# Get statistics for last 90 days
curl http://localhost:8004/audit-logs/stats?days=90
```

Response:
```json
{
  "total_entries": 1523,
  "entries_by_action": {
    "created": 450,
    "updated": 823,
    "completed": 200,
    "deleted": 50
  },
  "entries_by_user": {
    "456": 523,
    "789": 412,
    "123": 388
  },
  "oldest_entry": "2026-01-10T10:00:00Z",
  "newest_entry": "2026-02-09T15:30:00Z"
}
```

## Immutability

Audit logs are immutable by design:

1. **Database Triggers**: PostgreSQL triggers prevent UPDATE and DELETE operations
2. **No Update API**: Service provides no endpoints to modify audit logs
3. **Idempotent Writes**: Duplicate events (same event_id) are ignored
4. **Append-Only**: Only INSERT operations are allowed

## Compliance

The audit service supports compliance requirements:

- **SOC 2**: Complete audit trail of all data changes
- **GDPR**: Track who accessed/modified user data
- **HIPAA**: Audit trail for protected health information (if applicable)
- **ISO 27001**: Security event logging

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
dapr run --app-id audit --app-port 8000 --dapr-http-port 3500 --dapr-grpc-port 50001 -- python main.py
```

### Docker Build

```bash
# Build image
docker build -t todo/audit:latest .

# Run container
docker run -p 8000:8000 \
  -e DATABASE_URL="postgresql://user:pass@host:5432/todo_db" \
  todo/audit:latest
```

## Deployment

Deployed as part of the Phase V Helm chart:

```bash
helm install phase5-services \
  k8s-deployment/phase5/helm/phase5-services \
  --values k8s-deployment/phase5/helm/phase5-services/values-oke.yaml
```

## Troubleshooting

### Audit Logs Not Being Created

**Check event consumption**:
```bash
kubectl logs <pod-name> -c audit | grep "task.created"
```

**Check database**:
```bash
psql $DATABASE_URL -c "SELECT COUNT(*) FROM audit_log_entries;"
```

### Duplicate Audit Entries

**Check for duplicate event_ids**:
```bash
psql $DATABASE_URL -c "SELECT event_id, COUNT(*) FROM audit_log_entries GROUP BY event_id HAVING COUNT(*) > 1;"
```

This should return no results (idempotency working correctly).

## License

[Your License Here]

## Maintainers

- Todo Team <team@todo.example.com>
