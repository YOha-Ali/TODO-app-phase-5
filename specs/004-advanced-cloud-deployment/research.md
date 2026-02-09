# Research & Technology Decisions

**Feature**: Phase V - Advanced Cloud Deployment
**Date**: 2026-02-09
**Status**: Complete

## Overview

This document captures all technology decisions, patterns, and best practices researched for Phase V implementation. Each decision includes rationale, alternatives considered, and implementation guidance.

---

## 1. Dapr Integration Patterns

### Decision: Use Dapr Python SDK with FastAPI Dependency Injection

**Rationale**:
- Dapr Python SDK provides native async/await support compatible with FastAPI
- Dependency injection pattern allows clean separation of Dapr client from business logic
- Enables easy testing with mock Dapr clients
- Follows FastAPI best practices for external service integration

**Implementation Pattern**:
```python
from dapr.clients import DaprClient
from fastapi import Depends

def get_dapr_client():
    return DaprClient()

@app.post("/tasks")
async def create_task(task: Task, dapr: DaprClient = Depends(get_dapr_client)):
    # Business logic
    await dapr.publish_event(pubsub_name="kafka-pubsub", topic="todo.tasks.created", data=task.dict())
```

**Alternatives Considered**:
- Global Dapr client instance: Rejected due to testing difficulties and lifecycle management issues
- Direct HTTP calls to Dapr sidecar: Rejected due to lack of type safety and error handling

---

## 2. Event Publishing Strategy

### Decision: Fire-and-Forget with Background Tasks

**Rationale**:
- Event publishing must not block task operations (FR-005)
- FastAPI BackgroundTasks provides async execution without blocking response
- Dapr handles retry logic internally
- Failures are logged but don't impact user-facing operations

**Implementation Pattern**:
```python
from fastapi import BackgroundTasks

async def publish_task_event(event_type: str, task_data: dict):
    try:
        dapr_client = DaprClient()
        await dapr_client.publish_event(
            pubsub_name="kafka-pubsub",
            topic=f"todo.tasks.{event_type}",
            data=task_data,
            data_content_type="application/json"
        )
    except Exception as e:
        logger.error(f"Failed to publish event: {e}")
        # Don't raise - event publishing failure should not block task operation

@app.post("/tasks")
async def create_task(task: Task, background_tasks: BackgroundTasks):
    # Save task to database
    saved_task = db.save(task)

    # Publish event in background
    background_tasks.add_task(publish_task_event, "created", saved_task.dict())

    return saved_task
```

**Event Schema**: CloudEvents 1.0 standard
- `specversion`: "1.0"
- `type`: "com.todo.tasks.created"
- `source`: "todo-backend"
- `id`: UUID
- `time`: ISO 8601 timestamp
- `datacontenttype`: "application/json"
- `data`: Task payload

**Alternatives Considered**:
- Synchronous publishing with timeout: Rejected due to potential latency impact
- Outbox pattern with database: Rejected as over-engineering for current scale
- Message queue (RabbitMQ): Rejected in favor of Kafka for event streaming capabilities

---

## 3. Kafka/Redpanda Cloud Setup

### Decision: Redpanda Cloud Free Tier with SASL/SCRAM Authentication

**Rationale**:
- Redpanda Cloud free tier provides 10 GB storage, 10 MB/s throughput (sufficient for ~1000 events/day)
- Kafka-compatible API allows standard Kafka clients
- SASL/SCRAM authentication supported by Dapr Kafka component
- No operational overhead (managed service)

**Configuration**:
- **Bootstrap servers**: Provided by Redpanda Cloud
- **Authentication**: SASL/SCRAM-SHA-256
- **Topic naming**: `todo.{domain}.{event}` (e.g., `todo.tasks.created`)
- **Partitions**: 3 partitions per topic (allows parallel consumption)
- **Replication factor**: 3 (Redpanda Cloud default)
- **Retention**: 7 days (sufficient for event replay)

**Dapr Component Configuration**:
```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: kafka-pubsub
spec:
  type: pubsub.kafka
  version: v1
  metadata:
  - name: brokers
    value: "<redpanda-cloud-bootstrap-servers>"
  - name: authType
    value: "password"
  - name: saslUsername
    secretKeyRef:
      name: kafka-secrets
      key: username
  - name: saslPassword
    secretKeyRef:
      name: kafka-secrets
      key: password
  - name: maxMessageBytes
    value: "1048576"  # 1 MB max message size
```

**Alternatives Considered**:
- Apache Kafka on Oracle OKE: Rejected due to operational complexity and resource constraints
- AWS MSK: Rejected due to cost (not free tier)
- Azure Event Hubs: Rejected per constitutional constraint (no Azure)

---

## 4. Recurring Task Scheduling

### Decision: APScheduler with PostgreSQL Job Store

**Rationale**:
- APScheduler is lightweight and integrates well with FastAPI
- PostgreSQL job store provides persistence (survives service restarts)
- Supports cron expressions and interval-based schedules
- Distributed locking prevents duplicate task creation across replicas

**Implementation Pattern**:
```python
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore

jobstores = {
    'default': SQLAlchemyJobStore(url='postgresql://...')
}

scheduler = AsyncIOScheduler(jobstores=jobstores)

# Add recurring task job
scheduler.add_job(
    func=create_task_instance,
    trigger='cron',
    hour=9,
    minute=0,
    args=[recurring_task_id],
    id=f"recurring-{recurring_task_id}",
    replace_existing=True
)

scheduler.start()
```

**Missed Schedule Handling**:
- APScheduler `misfire_grace_time`: 300 seconds (5 minutes)
- If service is down longer, catch up on startup by checking last execution time
- Maximum lookback: 7 days (configurable)

**Alternatives Considered**:
- Celery Beat: Rejected due to additional Redis/RabbitMQ dependency and complexity
- Kubernetes CronJobs: Rejected due to lack of dynamic scheduling (requires manifest changes)
- Custom scheduler: Rejected due to reinventing the wheel

---

## 5. Dapr Jobs API for Reminders

### Decision: Use Dapr Jobs API (Alpha) with Fallback to APScheduler

**Rationale**:
- Dapr Jobs API is designed for distributed job scheduling
- Provides built-in persistence and distributed locking
- Simpler than managing APScheduler across replicas
- **Note**: Jobs API is alpha in Dapr 1.12, so include APScheduler as fallback

**Implementation Pattern**:
```python
from dapr.clients import DaprClient

async def schedule_reminder(task_id: str, due_date: datetime, reminder_offset: timedelta):
    reminder_time = due_date - reminder_offset

    dapr_client = DaprClient()
    await dapr_client.schedule_job(
        job_name=f"reminder-{task_id}",
        schedule=reminder_time.isoformat(),
        data={"task_id": task_id, "due_date": due_date.isoformat()},
        ttl="24h"  # Job expires 24 hours after scheduled time
    )
```

**Fallback Strategy**:
- If Dapr Jobs API is unavailable or unstable, use APScheduler with same pattern as recurring tasks
- Configuration flag to switch between Dapr Jobs and APScheduler

**Alternatives Considered**:
- APScheduler only: Rejected in favor of trying Dapr-native solution first
- Kubernetes CronJobs: Rejected due to lack of dynamic scheduling

---

## 6. Oracle OKE Deployment

### Decision: Oracle OKE Always Free Tier with Resource Optimization

**Rationale**:
- Always Free tier provides 2 OCPU, 12 GB RAM (sufficient with optimization)
- Managed Kubernetes reduces operational overhead
- Free tier is permanent (not trial-based)
- Supports standard Kubernetes features (LoadBalancer, PersistentVolumes)

**Resource Allocation Strategy**:
- **Existing services**: 1 OCPU, 6 GB RAM (estimated)
- **New services** (4 services):
  - Requests: 0.2 CPU, 256 MB RAM per service
  - Limits: 0.25 CPU, 512 MB RAM per service
- **Dapr sidecars** (4 sidecars):
  - Requests: 0.05 CPU, 64 MB RAM per sidecar
  - Limits: 0.1 CPU, 128 MB RAM per sidecar
- **Total new**: ~1 OCPU, 2 GB RAM
- **Buffer**: ~0.5 OCPU, 3.5 GB RAM for system pods and overhead

**Optimization Techniques**:
- Use Alpine-based Docker images (smaller memory footprint)
- Enable horizontal pod autoscaling (HPA) with min replicas = 1
- Use resource quotas to prevent resource exhaustion
- Monitor resource usage and adjust limits based on actual consumption

**Networking**:
- Use OKE LoadBalancer for ingress (included in free tier)
- Internal service communication via ClusterIP services
- Dapr service invocation for inter-service calls

**Alternatives Considered**:
- Self-managed Kubernetes on Oracle Compute: Rejected due to operational complexity
- Other cloud providers: Rejected per constitutional constraint (Oracle OKE only)

---

## 7. CI/CD Pipeline Design

### Decision: GitHub Actions with Multi-Stage Deployment

**Rationale**:
- GitHub Actions is free for public repositories
- Native integration with GitHub repository
- Supports matrix builds for multiple services
- Can deploy to both Minikube (local) and OKE (cloud)

**Pipeline Stages**:
1. **Build**: Build Docker images for all 4 services
2. **Test**: Run unit tests for each service
3. **Push**: Push images to Docker Hub (or Oracle Container Registry)
4. **Deploy**: Deploy to target environment (Minikube or OKE) using Helm

**Workflow Structure**:
```yaml
name: Phase V Deployment

on:
  push:
    branches: [004-advanced-cloud-deployment]
    paths:
      - 'services/**'
      - 'backend/events/**'
      - 'k8s-deployment/phase5/**'
      - 'dapr/components/**'

jobs:
  build:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        service: [recurring-tasks, reminder, notification, audit]
    steps:
      - uses: actions/checkout@v3
      - name: Build Docker image
        run: docker build -t ${{ secrets.DOCKER_USERNAME }}/todo-${{ matrix.service }}:${{ github.sha }} services/${{ matrix.service }}
      - name: Push to Docker Hub
        run: docker push ${{ secrets.DOCKER_USERNAME }}/todo-${{ matrix.service }}:${{ github.sha }}

  deploy-oke:
    needs: build
    runs-on: ubuntu-latest
    steps:
      - name: Setup kubectl
        uses: azure/setup-kubectl@v3
      - name: Deploy with Helm
        run: |
          helm upgrade --install phase5-services k8s-deployment/phase5/helm/phase5-services \
            --values k8s-deployment/phase5/helm/phase5-services/values-oke.yaml \
            --set image.tag=${{ github.sha }}
```

**Rollback Strategy**:
- Helm rollback command: `helm rollback phase5-services`
- Keep last 3 releases for rollback
- Health checks ensure failed deployments don't complete

**Alternatives Considered**:
- Jenkins: Rejected due to self-hosting requirement
- GitLab CI: Rejected in favor of GitHub-native solution
- ArgoCD: Rejected as over-engineering for current needs (consider for future)

---

## 8. State Management

### Decision: Dapr State Store with PostgreSQL Backend

**Rationale**:
- Reuse existing PostgreSQL database (no additional infrastructure)
- Dapr state store provides consistent API across services
- Supports transactions and strong consistency
- No additional cost (using existing Neon PostgreSQL)

**Use Cases**:
- Recurring tasks service: Track last execution time, next execution time
- Reminder service: Track reminder delivery status
- Notification service: Track notification read status

**Configuration**:
```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: statestore
spec:
  type: state.postgresql
  version: v1
  metadata:
  - name: connectionString
    secretKeyRef:
      name: db-secrets
      key: connectionString
```

**Alternatives Considered**:
- Redis: Rejected due to additional infrastructure requirement
- In-memory state: Rejected due to lack of persistence

---

## 9. Secrets Management

### Decision: Dapr Secrets Component with Kubernetes Secrets

**Rationale**:
- Kubernetes Secrets are native to K8s (no additional infrastructure)
- Dapr secrets component provides consistent API
- Supports secret rotation without code changes
- Works in both Minikube and OKE

**Secrets to Manage**:
- Kafka credentials (SASL username/password)
- Database connection string
- API keys (if needed for future integrations)

**Configuration**:
```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: kubernetes-secrets
spec:
  type: secretstores.kubernetes
  version: v1
  metadata: []
```

**Alternatives Considered**:
- HashiCorp Vault: Rejected due to operational complexity and cost
- AWS Secrets Manager: Rejected per constitutional constraint
- Environment variables: Rejected due to lack of rotation support

---

## 10. Testing Strategy

### Decision: Pytest with Docker Compose for Integration Tests

**Rationale**:
- Pytest is standard for Python testing
- Docker Compose allows local integration testing with Dapr
- Can test event flows end-to-end locally
- Fast feedback loop for developers

**Test Levels**:
1. **Unit Tests**: Test individual functions with mocked dependencies
2. **Integration Tests**: Test service with real Dapr sidecar and Kafka (Docker Compose)
3. **Contract Tests**: Validate event schemas match contracts
4. **End-to-End Tests**: Test full flow from task creation to audit log (manual initially)

**Docker Compose Setup**:
```yaml
version: '3'
services:
  recurring-tasks-service:
    build: ./services/recurring-tasks
    depends_on:
      - dapr-sidecar
      - kafka

  dapr-sidecar:
    image: daprio/daprd:1.12
    command: ["./daprd", "-app-id", "recurring-tasks", "-app-port", "8000"]

  kafka:
    image: redpandadata/redpanda:latest
    command: ["redpanda", "start", "--smp", "1"]
```

**Alternatives Considered**:
- Testcontainers: Rejected due to complexity for current needs
- Manual testing only: Rejected due to lack of automation

---

## Summary of Key Decisions

| Area | Decision | Rationale |
|------|----------|-----------|
| Event Publishing | Fire-and-forget with BackgroundTasks | Non-blocking, meets FR-005 |
| Event Streaming | Redpanda Cloud (Kafka) | Free tier, managed, Kafka-compatible |
| Service Mesh | Dapr | Pubsub, state, secrets, service invocation |
| Recurring Tasks | APScheduler with PostgreSQL | Lightweight, persistent, distributed-safe |
| Reminders | Dapr Jobs API (with APScheduler fallback) | Dapr-native, distributed scheduling |
| Cloud Platform | Oracle OKE Always Free | Free tier, managed K8s |
| CI/CD | GitHub Actions | Free, native integration |
| State Store | Dapr + PostgreSQL | Reuse existing DB, consistent API |
| Secrets | Dapr + Kubernetes Secrets | Native K8s, rotation support |
| Testing | Pytest + Docker Compose | Standard Python testing, local integration |

---

**Research Status**: ✅ Complete
**Next Phase**: Phase 1 - Design & Contracts (data-model.md, contracts/, quickstart.md)
