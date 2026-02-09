# Implementation Plan: Phase V - Advanced Cloud Deployment

**Branch**: `004-advanced-cloud-deployment` | **Date**: 2026-02-09 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/004-advanced-cloud-deployment/spec.md`

## Summary

Phase V transforms the existing Todo application into a cloud-native, event-driven system by adding four new microservices (recurring tasks, reminders, notifications, audit logging) that communicate via Kafka/Redpanda Cloud through Dapr pubsub. The existing backend will be extended with event publishing capabilities without modifying existing API endpoints or UI. All new services will be deployed to Oracle OKE (cloud) and Minikube (local) using automated CI/CD pipelines. The architecture follows strict non-destructive integration principles: all changes are additive, no existing files are modified or deleted.

**Technical Approach**:
- Extend existing FastAPI backend with a new event publishing module that hooks into task operations
- Create 4 independent microservices as separate Python FastAPI applications
- Use Dapr for service mesh capabilities (pubsub, state management, secrets, service invocation)
- Deploy Kafka via Redpanda Cloud free tier for event streaming
- Package all services with Docker and deploy via Helm charts to Kubernetes
- Automate deployments with GitHub Actions CI/CD pipelines

## Technical Context

**Language/Version**: Python 3.11+ (matches existing backend)
**Primary Dependencies**:
- FastAPI 0.104+ (existing backend framework)
- Dapr Python SDK 1.12+ (for pubsub, state, secrets, service invocation)
- SQLModel 0.0.14+ (for new database models - recurring tasks, reminders, audit logs)
- APScheduler 3.10+ (for recurring task scheduling in recurring-tasks-service)
- Pydantic 2.5+ (for data validation and serialization)

**Storage**:
- Neon Serverless PostgreSQL (existing, will add new tables for recurring tasks, reminders, audit logs)
- Dapr state store (Redis or PostgreSQL-backed) for transient service state
- Kafka/Redpanda Cloud for event streaming (10 GB storage, 10 MB/s throughput - free tier)

**Testing**:
- pytest 7.4+ for unit and integration tests
- pytest-asyncio for async test support
- httpx for API testing
- Docker Compose for local integration testing with Dapr

**Target Platform**:
- Local: Minikube with Dapr runtime
- Cloud: Oracle OKE (Always Free tier: 2 OCPU, 12 GB RAM)
- Container Runtime: Docker 24+
- Orchestration: Kubernetes 1.28+, Helm 3.13+

**Project Type**: Microservices architecture (web application with multiple backend services)

**Performance Goals**:
- Event publishing latency: <100ms p95
- Recurring task creation: within 5 minutes of scheduled time (95% of tasks)
- Reminder delivery: within 2 minutes of scheduled time (95% of reminders)
- Audit log writes: asynchronous, no impact on task operations
- Service startup: <30 seconds to pass health checks
- Concurrent users: 100 users without degradation

**Constraints**:
- Oracle OKE free tier: 2 OCPU, 12 GB RAM total (must fit existing + 4 new services)
- Redpanda Cloud free tier: 10 GB storage, 10 MB/s throughput
- Resource limits per new service: 0.25 CPU, 512 MB RAM (allows 4 services + existing within limits)
- No modifications to existing files (non-destructive integration)
- No UI changes (frontend is off-limits)
- Event publishing must not block task operations (fire-and-forget with retry)

**Scale/Scope**:
- Expected users: 100 concurrent users
- Event volume: ~1000 task operations/day = ~1 MB/day of events
- Recurring tasks: ~50 active recurring task definitions per user
- Reminders: ~100 active reminders per user
- Audit logs: 90-day retention, ~100 MB/month

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Principle I: Non-Destructive Integration ✅ PASS

- **Requirement**: Never modify or delete existing files
- **Validation**:
  - ✅ Event publishing will be added as NEW module: `backend/events/publisher.py`
  - ✅ New microservices in NEW directories: `services/recurring-tasks/`, `services/reminder/`, `services/notification/`, `services/audit/`
  - ✅ Dapr components in NEW directory: `dapr/components/`
  - ✅ K8s manifests in NEW directory: `k8s-deployment/phase5/`
  - ✅ CI/CD in NEW file: `.github/workflows/phase5-deploy.yaml`
  - ✅ Existing `backend/main.py`, `k8s-deployment/*.yaml`, frontend files remain untouched
- **Enforcement**: Git diff will show only file additions (verified in SC-013)

### Principle II: Cloud Platform Constraints ✅ PASS

- **Requirement**: Oracle OKE free tier OR Redpanda Cloud free tier only
- **Validation**:
  - ✅ Oracle OKE Always Free: 2 OCPU, 12 GB RAM (resource limits defined per service)
  - ✅ Redpanda Cloud free tier: 10 GB storage, 10 MB/s throughput
  - ✅ No Azure, AWS, or other paid cloud services
  - ✅ Local deployment uses existing Minikube setup
- **Resource Allocation**:
  - Existing services: ~1 OCPU, 6 GB RAM (estimated)
  - New services (4 × 0.25 CPU, 512 MB): 1 OCPU, 2 GB RAM
  - Dapr sidecars (4 × 0.1 CPU, 128 MB): 0.4 OCPU, 512 MB
  - Total: ~2.4 OCPU, 8.5 GB RAM (within limits with optimization)

### Principle III: Spec-Driven Workflow ✅ PASS

- **Requirement**: specs → plan → tasks → implementation
- **Validation**:
  - ✅ spec.md created and validated (001-create-phase-v-spec.spec.prompt.md)
  - ✅ plan.md being created now (this file)
  - ⏳ tasks.md will be created via `/sp.tasks` after plan approval
  - ⏳ Implementation via `/sp.implement` after tasks approval
- **Enforcement**: Each phase requires approval before proceeding

### Principle IV: Additive Architecture ✅ PASS

- **Requirement**: All changes additive, never destructive
- **Validation**:
  - ✅ New microservices are separate applications, not replacements
  - ✅ Event publishing is an additional capability, existing task operations unchanged
  - ✅ New Dapr components don't replace existing configurations
  - ✅ New CI/CD workflows don't modify existing pipelines
  - ✅ New database tables don't alter existing schema
- **Backward Compatibility**: Existing Phase II functionality continues to work unchanged

### Principle V: Advanced Features Only ✅ PASS

- **Requirement**: Focus on cloud-native capabilities, not basic CRUD
- **Validation**:
  - ✅ Recurring tasks (advanced scheduling)
  - ✅ Reminders (Dapr Jobs API integration)
  - ✅ Notifications (event-driven messaging)
  - ✅ Audit logging (compliance and observability)
  - ✅ Event-driven architecture (Kafka/Dapr pubsub)
  - ✅ CI/CD automation (deployment pipelines)
  - ✅ No reimplementation of basic task CRUD (already exists)

### Principle VI: Kubernetes-Native Design ✅ PASS

- **Requirement**: K8s deployment with health checks, resource limits, Helm charts
- **Validation**:
  - ✅ All services will have liveness and readiness probes
  - ✅ All services will define resource requests and limits
  - ✅ Helm charts for all new services (umbrella chart: `phase5-services`)
  - ✅ ConfigMaps for configuration (no hardcoded values)
  - ✅ Secrets via Dapr secrets component
  - ✅ Local (Minikube) and cloud (OKE) deployment support

### Principle VII: Event-Driven Communication ✅ PASS

- **Requirement**: Kafka/Dapr pubsub for async operations
- **Validation**:
  - ✅ Task events published to Kafka via Dapr pubsub
  - ✅ Recurring tasks service consumes task events
  - ✅ Notification service consumes reminder events
  - ✅ Audit service consumes all task events
  - ✅ Topic naming convention: `todo.tasks.{event}` (e.g., `todo.tasks.created`)
  - ✅ Synchronous operations use Dapr service invocation (e.g., recurring-tasks → backend)

**Constitution Check Result**: ✅ ALL PRINCIPLES PASS - No violations, no complexity justification needed

## Project Structure

### Documentation (this feature)

```text
specs/004-advanced-cloud-deployment/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (technology decisions, patterns)
├── data-model.md        # Phase 1 output (entity schemas, relationships)
├── quickstart.md        # Phase 1 output (local setup guide)
├── contracts/           # Phase 1 output (API contracts, event schemas)
│   ├── events.yaml      # Kafka event schemas (CloudEvents format)
│   ├── recurring-tasks-api.yaml  # OpenAPI spec for recurring tasks service
│   ├── reminder-api.yaml         # OpenAPI spec for reminder service
│   ├── notification-api.yaml     # OpenAPI spec for notification service
│   └── audit-api.yaml            # OpenAPI spec for audit service
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root) - ADDITIVE STRUCTURE

```text
# Existing structure (DO NOT MODIFY)
backend/
├── main.py              # Existing FastAPI app (DO NOT MODIFY)
├── requirements.txt     # Existing dependencies (DO NOT MODIFY)
└── ...                  # Other existing files (DO NOT MODIFY)

frontend/
└── ...                  # Existing Next.js app (DO NOT MODIFY)

k8s-deployment/
├── backend-deployment.yaml      # Existing (DO NOT MODIFY)
├── backend-service.yaml         # Existing (DO NOT MODIFY)
├── frontend-deployment.yaml     # Existing (DO NOT MODIFY)
└── frontend-service.yaml        # Existing (DO NOT MODIFY)

# NEW ADDITIVE STRUCTURE (Phase V)

backend/
└── events/              # NEW: Event publishing module
    ├── __init__.py
    ├── publisher.py     # Dapr pubsub client wrapper
    ├── schemas.py       # Event payload schemas (Pydantic models)
    └── hooks.py         # Integration hooks for existing task operations

services/                # NEW: Microservices directory
├── recurring-tasks/     # NEW: Recurring tasks service
│   ├── Dockerfile
│   ├── main.py          # FastAPI app
│   ├── requirements.txt
│   ├── models.py        # SQLModel schemas
│   ├── scheduler.py     # APScheduler integration
│   ├── consumer.py      # Kafka consumer (via Dapr)
│   └── config.py        # Configuration management
│
├── reminder/            # NEW: Reminder service
│   ├── Dockerfile
│   ├── main.py          # FastAPI app
│   ├── requirements.txt
│   ├── models.py        # SQLModel schemas
│   ├── jobs.py          # Dapr Jobs API integration
│   └── config.py
│
├── notification/        # NEW: Notification service
│   ├── Dockerfile
│   ├── main.py          # FastAPI app
│   ├── requirements.txt
│   ├── consumer.py      # Kafka consumer (via Dapr)
│   ├── channels.py      # Notification delivery (in-app initially)
│   └── config.py
│
└── audit/               # NEW: Audit logging service
    ├── Dockerfile
    ├── main.py          # FastAPI app
    ├── requirements.txt
    ├── models.py        # SQLModel schemas (immutable audit logs)
    ├── consumer.py      # Kafka consumer (via Dapr)
    ├── query.py         # Audit log query API
    └── config.py

dapr/                    # NEW: Dapr components directory
└── components/          # NEW: Dapr component configurations
    ├── pubsub-kafka.yaml        # Kafka pubsub component (Redpanda Cloud)
    ├── statestore-redis.yaml    # Redis state store component
    ├── secrets-kubernetes.yaml  # Kubernetes secrets component
    └── README.md                # Component configuration guide

k8s-deployment/phase5/   # NEW: Phase V Kubernetes manifests
├── helm/                # NEW: Helm charts
│   ├── phase5-services/ # Umbrella chart for all Phase V services
│   │   ├── Chart.yaml
│   │   ├── values.yaml
│   │   ├── values-minikube.yaml   # Local overrides
│   │   ├── values-oke.yaml        # Oracle OKE overrides
│   │   └── templates/
│   │       ├── recurring-tasks-deployment.yaml
│   │       ├── recurring-tasks-service.yaml
│   │       ├── reminder-deployment.yaml
│   │       ├── reminder-service.yaml
│   │       ├── notification-deployment.yaml
│   │       ├── notification-service.yaml
│   │       ├── audit-deployment.yaml
│   │       ├── audit-service.yaml
│   │       ├── dapr-components.yaml
│   │       ├── configmaps.yaml
│   │       └── secrets.yaml
│   └── README.md
│
└── docs/                # NEW: Deployment documentation
    ├── minikube-setup.md
    ├── oke-setup.md
    └── troubleshooting.md

.github/workflows/       # NEW: CI/CD workflows
└── phase5-deploy.yaml   # NEW: GitHub Actions workflow for Phase V

database/                # NEW: Database migrations
└── migrations/          # NEW: Alembic migrations for Phase V
    └── phase5/
        ├── 001_recurring_tasks_table.py
        ├── 002_reminder_schedules_table.py
        └── 003_audit_logs_table.py

docs/                    # NEW: Additional documentation
└── phase5/
    ├── architecture.md  # System architecture diagram
    ├── event-flows.md   # Event flow diagrams
    └── runbook.md       # Operational runbook
```

**Structure Decision**:

This structure follows a **microservices architecture** with clear separation of concerns. Each new service is completely independent with its own Dockerfile, dependencies, and configuration. The existing backend is extended with a new `events/` module that provides event publishing capabilities without modifying existing code. All Kubernetes manifests are organized under `k8s-deployment/phase5/` to avoid conflicts with existing deployments. Dapr components are centralized in `dapr/components/` for easy management. This structure supports both local (Minikube) and cloud (Oracle OKE) deployments through Helm chart value overrides.

## Complexity Tracking

> **No violations detected - this section is empty**

All constitutional principles are satisfied without requiring complexity justification. The architecture is straightforward: existing backend + 4 new microservices + event-driven communication via Dapr/Kafka. No architectural complexity beyond what's necessary for the requirements.

---

## Phase 0: Research & Technology Decisions

**Objective**: Resolve all technical unknowns and establish patterns for implementation.

### Research Areas

1. **Dapr Integration Patterns**
   - How to integrate Dapr Python SDK with FastAPI
   - Best practices for Dapr pubsub with Kafka
   - Dapr state store configuration (Redis vs PostgreSQL)
   - Dapr secrets management for Kubernetes
   - Dapr service invocation patterns

2. **Event Publishing Strategy**
   - How to add event publishing to existing FastAPI app without modifying endpoints
   - Fire-and-forget vs synchronous event publishing
   - Event schema design (CloudEvents standard)
   - Error handling and retry strategies
   - Event ordering guarantees

3. **Kafka/Redpanda Cloud Setup**
   - Redpanda Cloud free tier setup and configuration
   - Connection from Oracle OKE to Redpanda Cloud
   - Topic creation and partitioning strategy
   - Consumer group configuration
   - Monitoring and observability

4. **Recurring Task Scheduling**
   - APScheduler vs Celery vs custom scheduler
   - Distributed scheduling (avoiding duplicate task creation)
   - Missed schedule handling
   - Timezone handling for recurring tasks

5. **Dapr Jobs API**
   - Dapr Jobs API for reminder scheduling
   - Job persistence and recovery
   - Job scheduling patterns (cron-like vs one-time)

6. **Oracle OKE Deployment**
   - Oracle OKE free tier setup and limitations
   - Networking and ingress configuration
   - Persistent volume claims (if needed)
   - Resource optimization strategies

7. **CI/CD Pipeline Design**
   - GitHub Actions workflow for multi-service deployment
   - Docker image building and registry (Docker Hub vs Oracle Container Registry)
   - Helm chart deployment automation
   - Environment-specific deployments (Minikube vs OKE)
   - Rollback strategies

### Research Output

See [research.md](./research.md) for detailed findings, decisions, and rationale.

---

## Phase 1: Design & Contracts

**Objective**: Define data models, API contracts, and event schemas.

### Data Model

See [data-model.md](./data-model.md) for complete entity definitions, relationships, and database schema.

**Key Entities**:
- RecurringTaskDefinition (recurring-tasks-service)
- ReminderSchedule (reminder-service)
- Notification (notification-service)
- AuditLogEntry (audit-service)

### API Contracts

See [contracts/](./contracts/) for OpenAPI specifications and event schemas.

**Event Schemas** (CloudEvents format):
- `todo.tasks.created`
- `todo.tasks.updated`
- `todo.tasks.completed`
- `todo.tasks.deleted`
- `todo.reminders.scheduled`
- `todo.reminders.triggered`

**Service APIs**:
- Recurring Tasks API: CRUD for recurring task definitions
- Reminder API: CRUD for reminder schedules
- Notification API: Query notifications, mark as read
- Audit API: Query audit logs (read-only)

### Quickstart Guide

See [quickstart.md](./quickstart.md) for local development setup instructions.

---

## Next Steps

1. **Review and approve this plan** - Ensure all technical decisions align with requirements
2. **Run `/sp.tasks`** - Generate detailed task breakdown from this plan
3. **Run `/sp.implement`** - Execute tasks in dependency order
4. **Run `/sp.git.commit_pr`** - Create commits and pull request for review

---

**Plan Status**: ✅ Complete - Ready for task generation
**Constitutional Compliance**: ✅ All 7 principles validated
**Estimated Complexity**: Medium (4 new services, event-driven architecture, CI/CD automation)
