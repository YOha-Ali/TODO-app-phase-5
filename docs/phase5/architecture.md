# Phase V System Architecture

This document describes the complete system architecture for Phase V: Advanced Cloud Deployment.

## Overview

Phase V extends the Todo application with four new microservices that communicate via event-driven architecture using Kafka/Redpanda Cloud through Dapr service mesh.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           Oracle OKE Cluster                                 │
│                         (Always Free: 2 OCPU, 12 GB RAM)                     │
│                                                                               │
│  ┌────────────────────────────────────────────────────────────────────────┐ │
│  │                         Existing Services                               │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                 │ │
│  │  │   Frontend   │  │   Backend    │  │  PostgreSQL  │                 │ │
│  │  │   (React)    │  │  (FastAPI)   │  │   (Neon)     │                 │ │
│  │  └──────────────┘  └──────────────┘  └──────────────┘                 │ │
│  └────────────────────────────────────────────────────────────────────────┘ │
│                                    │                                          │
│                                    │ Event Publishing                         │
│                                    ▼                                          │
│  ┌────────────────────────────────────────────────────────────────────────┐ │
│  │                    Dapr Service Mesh Layer                              │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                 │ │
│  │  │ Kafka Pubsub │  │ State Store  │  │   Secrets    │                 │ │
│  │  │  Component   │  │  Component   │  │  Component   │                 │ │
│  │  └──────────────┘  └──────────────┘  └──────────────┘                 │ │
│  └────────────────────────────────────────────────────────────────────────┘ │
│                                    │                                          │
│                                    ▼                                          │
│  ┌────────────────────────────────────────────────────────────────────────┐ │
│  │                Kafka/Redpanda Cloud (Free Tier)                         │ │
│  │  Topics: task.created, task.updated, task.completed, task.deleted,     │ │
│  │          reminder.triggered                                             │ │
│  └────────────────────────────────────────────────────────────────────────┘ │
│                                    │                                          │
│                    ┌───────────────┼───────────────┬───────────────┐        │
│                    ▼               ▼               ▼               ▼        │
│  ┌────────────────────────────────────────────────────────────────────────┐ │
│  │                      Phase V Microservices                              │ │
│  │                                                                          │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌────────────┐ │ │
│  │  │  Recurring   │  │   Reminder   │  │ Notification │  │   Audit    │ │ │
│  │  │    Tasks     │  │   Service    │  │   Service    │  │  Service   │ │ │
│  │  │   Service    │  │              │  │              │  │            │ │ │
│  │  │              │  │              │  │              │  │            │ │ │
│  │  │ - APScheduler│  │ - APScheduler│  │ - Multi-     │  │ - Immutable│ │ │
│  │  │ - Cron Jobs  │  │ - Date Jobs  │  │   Channel    │  │   Logs     │ │ │
│  │  │ - Task       │  │ - Reminder   │  │ - In-App     │  │ - Query API│ │ │
│  │  │   Creation   │  │   Scheduling │  │ - Email (🔜) │  │ - Compliance│ │ │
│  │  │              │  │              │  │ - SMS (🔜)   │  │            │ │ │
│  │  └──────────────┘  └──────────────┘  └──────────────┘  └────────────┘ │ │
│  │       Port 8001         Port 8002         Port 8003         Port 8004  │ │
│  └────────────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Backend Event Publishing Module

**Location**: `backend/events/`

**Purpose**: Extends existing FastAPI backend to publish domain events to Kafka

**Components**:
- `schemas.py` - CloudEvents 1.0 schemas
- `publisher.py` - Dapr pubsub client wrapper
- `hooks.py` - Integration hooks for existing endpoints

**Integration**: Non-destructive - uses FastAPI BackgroundTasks to publish events without blocking responses

### 2. Recurring Tasks Service

**Port**: 8001
**Language**: Python 3.11 + FastAPI
**Database**: PostgreSQL (recurring_task_definitions table)

**Responsibilities**:
- Manage recurring task definitions (CRUD API)
- Schedule tasks using APScheduler with cron expressions
- Automatically create task instances via Dapr service invocation
- Track last execution time

**Key Technologies**:
- APScheduler with PostgreSQL job store
- Dapr service invocation (to call backend)
- Kafka consumer (task.created events)

### 3. Reminder Service

**Port**: 8002
**Language**: Python 3.11 + FastAPI
**Database**: PostgreSQL (reminder_schedules table)

**Responsibilities**:
- Listen to task.created/updated events
- Schedule reminders for tasks with due dates
- Trigger reminders at scheduled time
- Publish reminder.triggered events to Kafka
- Cancel reminders when tasks are completed/deleted

**Key Technologies**:
- APScheduler with date-based triggers
- Dapr pubsub (consumer and publisher)
- Kafka topics: task.*, reminder.triggered

### 4. Notification Service

**Port**: 8003
**Language**: Python 3.11 + FastAPI
**Database**: PostgreSQL (notifications table)

**Responsibilities**:
- Listen to reminder.triggered events
- Create and deliver notifications to users
- Support multiple channels (in-app, email, SMS, push)
- Track notification delivery status
- Provide API for marking notifications as read

**Key Technologies**:
- Dapr pubsub (consumer)
- Multi-channel delivery architecture
- Retry logic for failed deliveries

**Channels**:
- ✅ In-App (implemented)
- 🔜 Email (future)
- 🔜 SMS (future)
- 🔜 Push (future)

### 5. Audit Service

**Port**: 8004
**Language**: Python 3.11 + FastAPI
**Database**: PostgreSQL (audit_log_entries table)

**Responsibilities**:
- Listen to all task events (created/updated/completed/deleted)
- Log all events to immutable audit trail
- Provide query API for audit logs
- Support compliance reporting
- Track complete task history

**Key Technologies**:
- Dapr pubsub (consumer for all task topics)
- PostgreSQL with immutability triggers
- Idempotent event processing (using event_id)

**Features**:
- Immutable logs (cannot be modified or deleted)
- 90-day retention policy
- Rich query API with filters
- Task history tracking
- User activity tracking

## Data Flow

### Task Creation Flow

```
1. User creates task via Frontend
2. Frontend → Backend API (POST /tasks)
3. Backend saves task to PostgreSQL
4. Backend publishes task.created event (BackgroundTasks)
5. Dapr sidecar → Kafka (todo.tasks.created topic)
6. Kafka → Multiple consumers:
   a. Recurring Tasks Service (tracks if from recurring definition)
   b. Reminder Service (schedules reminder if has due_date)
   c. Audit Service (logs creation event)
```

### Reminder Trigger Flow

```
1. APScheduler triggers reminder job
2. Reminder Service publishes reminder.triggered event
3. Dapr sidecar → Kafka (todo.reminders.triggered topic)
4. Kafka → Notification Service
5. Notification Service creates notification
6. Notification Service delivers via channel (in-app)
7. User retrieves notification via API
```

### Recurring Task Execution Flow

```
1. APScheduler triggers recurring task job (based on cron)
2. Recurring Tasks Service calls Backend via Dapr service invocation
3. Backend creates new task instance
4. Backend publishes task.created event
5. Event flow continues as normal task creation
```

## Deployment Architecture

### Kubernetes Resources

**Namespaces**: default

**Deployments** (Phase V):
- recurring-tasks (1 replica)
- reminder (1 replica)
- notification (1 replica)
- audit (1 replica)

**Services** (ClusterIP):
- recurring-tasks:8001
- reminder:8002
- notification:8003
- audit:8004

**ConfigMaps**:
- phase5-config (Kafka topics, Dapr component names)

**Secrets**:
- kafka-secrets (Redpanda Cloud credentials)
- db-secrets (Neon PostgreSQL connection string)

**Dapr Components**:
- kafka-pubsub (pubsub.kafka)
- statestore (state.postgresql)
- kubernetes-secrets (secretstores.kubernetes)

### Resource Allocation

**Per Service**:
- CPU: 200m (request), 250m (limit)
- Memory: 256 MB (request), 512 MB (limit)

**Per Dapr Sidecar**:
- CPU: 50m (request), 100m (limit)
- Memory: 64 MB (request), 128 MB (limit)

**Total Phase V**:
- CPU: ~1 OCPU (4 services + 4 sidecars)
- Memory: ~2 GB

**OKE Free Tier Budget**:
- Total: 2 OCPU, 12 GB RAM
- Existing: ~1 OCPU, 6 GB RAM
- Phase V: ~1 OCPU, 2 GB RAM
- Buffer: ~0.5 OCPU, 3.5 GB RAM

## External Dependencies

### Redpanda Cloud (Kafka)

**Tier**: Free (10 GB storage, 10 MB/s throughput)
**Topics**: 6 topics (task.*, reminder.*)
**Retention**: 7 days
**Authentication**: SASL/SCRAM-SHA-256

### Neon PostgreSQL

**Tier**: Free (0.5 GB storage)
**Tables**:
- Existing: tasks, users
- Phase V: recurring_task_definitions, reminder_schedules, notifications, audit_log_entries
- Dapr: dapr_state, dapr_metadata, apscheduler_jobs

### Oracle OKE

**Tier**: Always Free (2 OCPU, 12 GB RAM)
**Nodes**: 2 nodes (1 OCPU, 6 GB each)
**Kubernetes**: v1.28+
**Dapr**: v1.12+

## Security

### Authentication & Authorization

- Services communicate via Dapr service invocation (mTLS)
- Kafka uses SASL/SCRAM authentication
- Database uses SSL connections (Neon)
- Kubernetes secrets for credentials

### Network Security

- Services use ClusterIP (internal only)
- Dapr sidecars handle service-to-service communication
- No direct external access to Phase V services

### Data Security

- Audit logs are immutable (compliance)
- Database triggers prevent modification
- Event data stored as JSON (encrypted at rest by Neon)

## Scalability

### Current Limitations (Free Tier)

- Single replica per service (resource constraints)
- No horizontal pod autoscaling
- Limited to 2 OCPU total

### Future Scaling (Paid Tier)

- Horizontal pod autoscaling (2-5 replicas per service)
- Increased resource limits
- Redis cache for state store
- Separate Kafka cluster

## Monitoring & Observability

### Metrics

- Dapr metrics (port 9090)
- Service health endpoints (/health, /health/ready)
- APScheduler job metrics

### Logging

- Structured JSON logs
- Log levels: DEBUG, INFO, WARNING, ERROR
- Centralized logging (future: Loki)

### Tracing

- Dapr distributed tracing (future: Jaeger)
- CloudEvents correlation IDs

## Disaster Recovery

### Backup Strategy

- Database: Neon automatic backups (7-day retention)
- Kubernetes: Export manifests regularly
- Secrets: Store in secure vault (1Password, etc.)

### Recovery Procedures

1. Database: Restore from Neon backup
2. Kubernetes: Reapply manifests
3. Secrets: Recreate from vault
4. Dapr: Reapply components
5. Services: Redeploy via Helm

## Future Enhancements

- [ ] WebSocket support for real-time notifications
- [ ] Email/SMS notification channels
- [ ] Redis cache for improved performance
- [ ] Prometheus + Grafana monitoring
- [ ] Jaeger distributed tracing
- [ ] ArgoCD for GitOps deployment
- [ ] Multi-region deployment
- [ ] Horizontal pod autoscaling
