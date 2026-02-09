# Event Publishing Integration Guide

This guide explains how to integrate event publishing into the existing Todo backend without modifying existing files.

## Overview

The event publishing module (`backend/events/`) provides hook functions that can be called from existing API endpoints to publish events to Kafka via Dapr. Integration is designed to be **non-destructive** - you add event publishing calls without changing existing business logic.

## Prerequisites

1. **Dapr Runtime**: Dapr sidecar must be running alongside the backend service
2. **Kafka/Redpanda**: Kafka cluster (Redpanda Cloud) must be accessible
3. **Dapr Components**: Dapr pubsub component (`kafka-pubsub`) must be configured

## Installation

### 1. Install Dependencies

```bash
pip install -r backend/events/requirements-events.txt
```

This installs:
- `dapr>=1.12.0` - Dapr Python SDK
- `pydantic>=2.5.0` - Data validation (CloudEvents)

### 2. Verify Dapr Sidecar

Ensure Dapr sidecar is running on port 50001 (default):

```bash
# Check if Dapr sidecar is running
curl http://localhost:3500/v1.0/healthz

# Expected response: HTTP 204 No Content
```

### 3. Configure Dapr Pubsub Component

Apply the Kafka pubsub component:

```bash
kubectl apply -f dapr/components/pubsub-kafka.yaml
```

Verify component is loaded:

```bash
dapr components -k
# Should show: kafka-pubsub (pubsub.kafka)
```

## Integration Patterns

### Pattern 1: Background Task (Recommended)

Use FastAPI `BackgroundTasks` to publish events asynchronously without blocking the HTTP response.

**Example: Task Creation**

```python
from fastapi import BackgroundTasks
from backend.events.hooks import publish_task_created_event

@app.post("/tasks")
async def create_task(task: TaskCreate, background_tasks: BackgroundTasks):
    # Existing logic - save task to database
    saved_task = db.save(task)

    # Add event publishing as background task (non-blocking)
    background_tasks.add_task(
        publish_task_created_event,
        task_id=saved_task.id,
        user_id=saved_task.user_id,
        description=saved_task.description,
        is_complete=saved_task.is_complete,
        due_date=saved_task.due_date
    )

    # Return response immediately (event publishing happens in background)
    return saved_task
```

**Example: Task Update**

```python
from backend.events.hooks import publish_task_updated_event, compute_task_changes

@app.put("/tasks/{task_id}")
async def update_task(
    task_id: int,
    task_update: TaskUpdate,
    background_tasks: BackgroundTasks
):
    # Existing logic - get old task state
    old_task = db.get_task(task_id)

    # Existing logic - update task
    updated_task = db.update(task_id, task_update)

    # Compute changes between old and new state
    changes = compute_task_changes(
        old_task=old_task.dict(),
        new_task=updated_task.dict()
    )

    # Publish event only if there are actual changes
    if changes:
        background_tasks.add_task(
            publish_task_updated_event,
            task_id=updated_task.id,
            user_id=updated_task.user_id,
            changes=changes
        )

    return updated_task
```

**Example: Task Completion**

```python
from backend.events.hooks import publish_task_completed_event

@app.patch("/tasks/{task_id}/complete")
async def complete_task(task_id: int, background_tasks: BackgroundTasks):
    # Existing logic - mark task as complete
    completed_task = db.mark_complete(task_id)

    # Publish completion event
    background_tasks.add_task(
        publish_task_completed_event,
        task_id=completed_task.id,
        user_id=completed_task.user_id
    )

    return completed_task
```

**Example: Task Deletion**

```python
from backend.events.hooks import publish_task_deleted_event

@app.delete("/tasks/{task_id}")
async def delete_task(task_id: int, background_tasks: BackgroundTasks):
    # Existing logic - get task before deletion
    task = db.get_task(task_id)

    # Existing logic - delete task
    db.delete(task_id)

    # Publish deletion event
    background_tasks.add_task(
        publish_task_deleted_event,
        task_id=task.id,
        user_id=task.user_id
    )

    return {"message": "Task deleted"}
```

### Pattern 2: Direct Async Call (Alternative)

If you need to know if event publishing succeeded before returning the response:

```python
from backend.events.hooks import publish_task_created_event

@app.post("/tasks")
async def create_task(task: TaskCreate):
    # Save task
    saved_task = db.save(task)

    # Publish event and wait for result
    success = await publish_task_created_event(
        task_id=saved_task.id,
        user_id=saved_task.user_id,
        description=saved_task.description
    )

    if not success:
        # Log warning but don't fail the request
        logger.warning(f"Failed to publish event for task {saved_task.id}")

    return saved_task
```

**Note**: This pattern adds ~10-50ms latency to the response. Use Pattern 1 (BackgroundTasks) for better performance.

## Event Types and Topics

| Event Type | Topic | When to Publish |
|------------|-------|-----------------|
| `task.created` | `todo.tasks.created` | After task is saved to database |
| `task.updated` | `todo.tasks.updated` | After task is updated in database |
| `task.completed` | `todo.tasks.completed` | After task is marked complete |
| `task.deleted` | `todo.tasks.deleted` | After task is deleted from database |

## Error Handling

Event publishing uses **fire-and-forget** semantics:
- Publishing failures are logged but do not raise exceptions
- Task operations succeed even if event publishing fails
- This ensures event publishing never blocks or breaks existing functionality

**Logging**:
```python
# Success
INFO: Published task.created event for task_id=123

# Failure
WARNING: Failed to publish task.created event for task_id=123
ERROR: Dapr internal error publishing event to topic 'todo.tasks.created': connection refused
```

## Testing

### Unit Tests

Mock the event publishing hooks in your tests:

```python
from unittest.mock import AsyncMock, patch

@patch('backend.events.hooks.publish_task_created_event', new_callable=AsyncMock)
async def test_create_task(mock_publish):
    # Test task creation
    response = await client.post("/tasks", json={"description": "Test task"})
    assert response.status_code == 200

    # Verify event publishing was called
    mock_publish.assert_called_once()
```

### Integration Tests

Test with real Dapr sidecar and Kafka:

```bash
# Start Dapr sidecar
dapr run --app-id todo-backend --app-port 8000 --dapr-http-port 3500 --dapr-grpc-port 50001

# Run backend
python backend/main.py

# Create a task and verify event is published
curl -X POST http://localhost:8000/tasks -d '{"description": "Test task"}'

# Check Kafka topic for event
dapr publish --publish-app-id test --pubsub kafka-pubsub --topic todo.tasks.created --data '{}'
```

## Troubleshooting

### Event Not Published

**Symptom**: No events appear in Kafka topics

**Checks**:
1. Verify Dapr sidecar is running: `curl http://localhost:3500/v1.0/healthz`
2. Check Dapr component is loaded: `dapr components -k`
3. Verify Kafka credentials in secret: `kubectl get secret kafka-secrets`
4. Check backend logs for errors: `kubectl logs <pod> -c todo-backend`
5. Check Dapr sidecar logs: `kubectl logs <pod> -c daprd`

### Dapr Connection Refused

**Symptom**: `ERROR: Dapr internal error: connection refused`

**Solution**: Ensure Dapr sidecar is running on the expected port (50001 for gRPC)

```bash
# Check Dapr sidecar port
kubectl get pod <pod> -o jsonpath='{.spec.containers[?(@.name=="daprd")].ports}'
```

### Event Schema Validation Errors

**Symptom**: Events are published but consumers reject them

**Solution**: Verify event schema matches CloudEvents 1.0 specification

```python
# Test event schema
from backend.events.schemas import build_task_created_event

event = build_task_created_event(
    task_id=1,
    user_id=1,
    description="Test"
)

print(event.model_dump_json(indent=2))
# Verify: specversion, type, source, id, time, data fields are present
```

## Performance Considerations

### Latency Impact

- **Pattern 1 (BackgroundTasks)**: ~0-5ms overhead (event publishing happens after response)
- **Pattern 2 (Direct Async)**: ~10-50ms overhead (event publishing before response)

**Recommendation**: Use Pattern 1 (BackgroundTasks) for production

### Resource Usage

- **Memory**: ~10 MB per EventPublisher instance
- **CPU**: Negligible (<1% per event)
- **Network**: ~1-5 KB per event (depends on payload size)

### Scaling

- Event publishing is stateless and scales horizontally
- Dapr handles connection pooling and retry logic
- Kafka partitioning ensures ordering per task (partition key = task_id)

## Migration Strategy

### Phase 1: Add Event Publishing (Non-Breaking)

1. Install dependencies: `pip install -r backend/events/requirements-events.txt`
2. Add event publishing calls to existing endpoints (using BackgroundTasks)
3. Deploy with Dapr sidecar
4. Verify events are published to Kafka

**No changes to existing API behavior** - events are published in background

### Phase 2: Deploy Event Consumers

1. Deploy new microservices (recurring-tasks, reminder, notification, audit)
2. Verify consumers are processing events
3. Monitor for errors and adjust as needed

### Phase 3: Enable Advanced Features

1. Enable recurring tasks feature in UI
2. Enable reminders and notifications
3. Enable audit log queries

## Next Steps

After integrating event publishing:

1. **Deploy Dapr Components**: Apply `dapr/components/` to Kubernetes
2. **Deploy Microservices**: Deploy Phase V services (recurring-tasks, reminder, notification, audit)
3. **Monitor Events**: Use Kafka UI or CLI to verify events are flowing
4. **Test End-to-End**: Create tasks and verify events trigger downstream actions

## References

- [Dapr Pubsub Documentation](https://docs.dapr.io/developing-applications/building-blocks/pubsub/)
- [CloudEvents 1.0 Specification](https://github.com/cloudevents/spec/blob/v1.0/spec.md)
- [FastAPI Background Tasks](https://fastapi.tiangolo.com/tutorial/background-tasks/)
- [Event Schemas](../specs/004-advanced-cloud-deployment/contracts/events.yaml)
