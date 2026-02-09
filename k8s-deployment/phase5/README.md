# Phase V: Advanced Cloud Deployment

Complete event-driven microservices architecture for the Todo application with recurring tasks, reminders, notifications, and audit logging.

## Overview

Phase V transforms the Todo application into a cloud-native, event-driven system by adding four new microservices that communicate via Kafka/Redpanda Cloud through Dapr service mesh. All changes are **non-destructive** - existing functionality remains unchanged while new capabilities are added.

## Features

### 🔄 Recurring Tasks (Priority: P2)
- Create recurring task definitions with cron expressions
- Automatic task instance creation based on schedule
- Track last execution time and next run time
- Manage recurring tasks via REST API

### ⏰ Task Reminders (Priority: P3)
- Automatic reminder scheduling for tasks with due dates
- Configurable reminder offset (default: 1 hour before)
- Reminder rescheduling when due dates change
- Reminder cancellation when tasks are completed/deleted

### 🔔 Notifications (Priority: P3)
- Multi-channel notification delivery (in-app, email, SMS, push)
- In-app notifications (implemented)
- Notification read status tracking
- Retry logic for failed deliveries

### 📋 Audit Logging (Priority: P4)
- Immutable audit trail for all task operations
- Complete task history tracking
- User activity monitoring
- Compliance reporting (SOC 2, GDPR, HIPAA)
- 90-day retention policy

### 🚀 Cloud Deployment (Priority: P1)
- Automated CI/CD with GitHub Actions
- Kubernetes deployment with Helm charts
- Oracle OKE (Always Free tier) support
- Minikube support for local development

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Todo Application                          │
│                                                               │
│  Existing: Frontend + Backend + PostgreSQL                   │
│                         │                                     │
│                         │ Event Publishing                    │
│                         ▼                                     │
│              ┌──────────────────┐                            │
│              │ Kafka/Redpanda   │                            │
│              │     Cloud        │                            │
│              └────────┬─────────┘                            │
│                       │                                       │
│        ┌──────────────┼──────────────┬──────────────┐       │
│        ▼              ▼              ▼              ▼       │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │Recurring │  │ Reminder │  │Notification│ │  Audit   │   │
│  │  Tasks   │  │ Service  │  │  Service  │  │ Service  │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## Quick Start

### Prerequisites

- Kubernetes cluster (Minikube or Oracle OKE)
- Helm 3.13+
- Dapr 1.12+
- Docker 24+
- kubectl 1.28+

### Local Deployment (Minikube)

```bash
# 1. Start Minikube
minikube start --cpus=4 --memory=8192

# 2. Initialize Dapr
dapr init -k

# 3. Create secrets
kubectl create secret generic kafka-secrets \
  --from-literal=brokers="localhost:19092" \
  --from-literal=username="" \
  --from-literal=password=""

kubectl create secret generic db-secrets \
  --from-literal=connectionString="postgresql://user:pass@host:5432/db"

# 4. Deploy Dapr components
kubectl apply -f dapr/components/

# 5. Build images
eval $(minikube docker-env)
docker build -t todo/recurring-tasks:latest services/recurring-tasks/
docker build -t todo/reminder:latest services/reminder/
docker build -t todo/notification:latest services/notification/
docker build -t todo/audit:latest services/audit/

# 6. Deploy with Helm
helm install phase5-services \
  k8s-deployment/phase5/helm/phase5-services \
  -f k8s-deployment/phase5/helm/phase5-services/values-minikube.yaml

# 7. Verify
kubectl get pods -l app.kubernetes.io/part-of=phase5-services
```

### Cloud Deployment (Oracle OKE)

See [OKE Setup Guide](docs/oke-setup.md) for detailed instructions.

## Project Structure

```
Todo_Phase_5/
├── backend/
│   └── events/                    # Event publishing module
│       ├── schemas.py             # CloudEvents schemas
│       ├── publisher.py           # Dapr pubsub client
│       ├── hooks.py               # Integration hooks
│       ├── requirements-events.txt
│       └── INTEGRATION.md
├── services/
│   ├── recurring-tasks/           # Recurring tasks service
│   ├── reminder/                  # Reminder service
│   ├── notification/              # Notification service
│   └── audit/                     # Audit service
├── dapr/
│   └── components/                # Dapr component configs
│       ├── pubsub-kafka.yaml
│       ├── statestore-postgres.yaml
│       └── secrets-kubernetes.yaml
├── k8s-deployment/
│   └── phase5/
│       ├── helm/                  # Helm charts
│       │   └── phase5-services/
│       ├── docs/                  # Deployment guides
│       └── secrets-template.yaml
├── database/
│   └── migrations/
│       └── phase5/                # Database migrations
├── .github/
│   └── workflows/
│       └── phase5-deploy.yaml     # CI/CD pipeline
├── docs/
│   └── phase5/                    # Architecture docs
└── specs/
    └── 004-advanced-cloud-deployment/
        ├── spec.md                # Feature specification
        ├── plan.md                # Implementation plan
        ├── tasks.md               # Task breakdown
        └── contracts/             # API contracts
```

## Services

### Recurring Tasks Service (Port 8001)

**Purpose**: Manage recurring task definitions and automatically create task instances

**API Endpoints**:
- `POST /recurring-tasks` - Create recurring task
- `GET /recurring-tasks` - List recurring tasks
- `PUT /recurring-tasks/{id}` - Update recurring task
- `DELETE /recurring-tasks/{id}` - Delete recurring task

**Technologies**: FastAPI, APScheduler, PostgreSQL, Dapr

### Reminder Service (Port 8002)

**Purpose**: Schedule and trigger reminders for tasks with due dates

**Event Subscriptions**:
- `task.created` - Schedule reminder
- `task.updated` - Reschedule reminder
- `task.completed` - Cancel reminder
- `task.deleted` - Cancel reminder

**Technologies**: FastAPI, APScheduler, PostgreSQL, Dapr

### Notification Service (Port 8003)

**Purpose**: Deliver notifications to users via multiple channels

**API Endpoints**:
- `GET /notifications` - List notifications
- `PATCH /notifications/{id}/read` - Mark as read

**Event Subscriptions**:
- `reminder.triggered` - Create and deliver notification

**Technologies**: FastAPI, PostgreSQL, Dapr

### Audit Service (Port 8004)

**Purpose**: Maintain immutable audit trail for compliance

**API Endpoints**:
- `GET /audit-logs` - Query audit logs
- `GET /audit-logs/task/{id}/history` - Task history
- `GET /audit-logs/user/{id}/activity` - User activity
- `GET /audit-logs/stats` - Statistics

**Event Subscriptions**:
- `task.created` - Log creation
- `task.updated` - Log update
- `task.completed` - Log completion
- `task.deleted` - Log deletion

**Technologies**: FastAPI, PostgreSQL, Dapr

## Documentation

- [System Architecture](docs/phase5/architecture.md)
- [Event Flows](docs/phase5/event-flows.md)
- [Operational Runbook](docs/phase5/runbook.md)
- [Minikube Setup](k8s-deployment/phase5/docs/minikube-setup.md)
- [Oracle OKE Setup](k8s-deployment/phase5/docs/oke-setup.md)
- [Troubleshooting Guide](k8s-deployment/phase5/docs/troubleshooting.md)

## Technology Stack

- **Language**: Python 3.11
- **Framework**: FastAPI 0.104+
- **Database**: PostgreSQL (Neon Serverless)
- **Event Streaming**: Kafka/Redpanda Cloud
- **Service Mesh**: Dapr 1.12+
- **Orchestration**: Kubernetes 1.28+
- **Package Manager**: Helm 3.13+
- **CI/CD**: GitHub Actions
- **Cloud Platform**: Oracle OKE (Always Free tier)

## Resource Requirements

### Development (Minikube)
- CPU: 4 cores
- Memory: 8 GB RAM
- Disk: 20 GB

### Production (Oracle OKE Free Tier)
- CPU: 2 OCPU (ARM-based Ampere A1)
- Memory: 12 GB RAM
- Storage: 200 GB block storage

**Phase V Allocation**:
- 4 services × 250m CPU = 1 OCPU
- 4 services × 512 MB = 2 GB RAM
- 4 Dapr sidecars × 100m CPU = 0.4 OCPU
- 4 Dapr sidecars × 128 MB = 512 MB RAM

## CI/CD Pipeline

GitHub Actions workflow automatically:
1. Builds Docker images for all services
2. Pushes images to Docker Hub
3. Deploys to Minikube (on feature branch)
4. Deploys to Oracle OKE (on main branch)
5. Runs smoke tests
6. Rolls back on failure

**Trigger**: Push to `004-advanced-cloud-deployment` or `main` branch

## Monitoring

### Health Checks

All services expose:
- `GET /health` - Liveness probe
- `GET /health/ready` - Readiness probe

### Metrics

- Dapr metrics on port 9090
- Service-specific metrics (future: Prometheus)

### Logging

- Structured JSON logs
- Log levels: DEBUG, INFO, WARNING, ERROR
- Centralized logging (future: Loki)

## Security

- **Authentication**: SASL/SCRAM for Kafka
- **Encryption**: TLS for database connections
- **Secrets**: Kubernetes secrets via Dapr
- **Network**: mTLS via Dapr service mesh
- **Audit**: Immutable audit logs for compliance

## Compliance

- **SOC 2**: Complete audit trail
- **GDPR**: User data access tracking
- **HIPAA**: Audit logging (if applicable)
- **ISO 27001**: Security event logging

## Contributing

1. Create feature branch from `main`
2. Make changes following non-destructive principles
3. Test locally with Minikube
4. Create pull request
5. CI/CD will automatically deploy and test

## License

[Your License Here]

## Support

- **Documentation**: See `docs/phase5/` directory
- **Issues**: Open an issue in the repository
- **Dapr**: https://docs.dapr.io/
- **Kubernetes**: https://kubernetes.io/docs/

## Maintainers

- Todo Team <team@todo.example.com>

---

**Phase V Status**: ✅ Complete

**Implementation Date**: February 2026

**Version**: 1.0.0
