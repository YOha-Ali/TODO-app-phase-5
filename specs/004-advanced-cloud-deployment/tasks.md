# Tasks: Phase V - Advanced Cloud Deployment

**Input**: Design documents from `/specs/004-advanced-cloud-deployment/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: Tests are NOT requested in the specification. This task list focuses on implementation only.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4, US5)
- Include exact file paths in descriptions

## Path Conventions

- **Microservices**: `services/<service-name>/`
- **Backend extensions**: `backend/events/`
- **Dapr components**: `dapr/components/`
- **Kubernetes**: `k8s-deployment/phase5/`
- **CI/CD**: `.github/workflows/`
- **Database**: `database/migrations/phase5/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Create directory structure and initialize project files

- [x] T001 Create services directory structure at repository root
- [x] T002 [P] Create dapr/components directory for Dapr component configurations
- [x] T003 [P] Create k8s-deployment/phase5 directory for Phase V Kubernetes manifests
- [x] T004 [P] Create database/migrations/phase5 directory for database migrations
- [x] T005 [P] Create .github/workflows directory for CI/CD pipelines
- [x] T006 [P] Create backend/events directory for event publishing module

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Database Migrations

- [x] T007 [P] Create migration 001_recurring_tasks_table.py in database/migrations/phase5/
- [x] T008 [P] Create migration 002_extend_tasks_table.py in database/migrations/phase5/
- [x] T009 [P] Create migration 003_reminder_schedules_table.py in database/migrations/phase5/
- [x] T010 [P] Create migration 004_notifications_table.py in database/migrations/phase5/
- [x] T011 [P] Create migration 005_audit_log_entries_table.py in database/migrations/phase5/

### Dapr Components

- [x] T012 [P] Create Dapr Kafka pubsub component in dapr/components/pubsub-kafka.yaml
- [x] T013 [P] Create Dapr PostgreSQL state store component in dapr/components/statestore-postgres.yaml
- [x] T014 [P] Create Dapr Kubernetes secrets component in dapr/components/secrets-kubernetes.yaml
- [x] T015 Create Dapr components README in dapr/components/README.md

### Kubernetes Secrets

- [x] T016 Create Kubernetes secret template for Kafka credentials in k8s-deployment/phase5/secrets-template.yaml
- [x] T017 Create Kubernetes secret template for database connection in k8s-deployment/phase5/db-secret-template.yaml

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Event-Driven Task State Management (Priority: P1) 🎯 MVP

**Goal**: Extend existing backend to publish domain events to Kafka whenever tasks are created, updated, completed, or deleted

**Independent Test**: Create/update/delete tasks through existing web UI and verify events are published to Kafka topics without any changes to existing UI or API behavior

### Implementation for User Story 1

- [x] T018 [P] [US1] Create event schemas module in backend/events/schemas.py
- [x] T019 [P] [US1] Create Dapr pubsub client wrapper in backend/events/publisher.py
- [x] T020 [US1] Create event hooks module in backend/events/hooks.py
- [x] T021 [US1] Create __init__.py for events module in backend/events/__init__.py
- [x] T022 [US1] Create requirements-events.txt with Dapr SDK dependencies in backend/events/requirements-events.txt
- [x] T023 [US1] Create integration guide in backend/events/INTEGRATION.md

**Checkpoint**: At this point, User Story 1 should be fully functional - existing backend publishes events to Kafka

---

## Phase 4: User Story 5 - Cloud Deployment Automation (Priority: P1)

**Goal**: Automated CI/CD pipelines that deploy all services to Oracle OKE (cloud) and Minikube (local) without modifying existing infrastructure

**Independent Test**: Trigger CI/CD pipeline via git push and verify all new services are deployed to target environment without changes to existing deployments

### Helm Charts

- [x] T024 [P] [US5] Create Helm Chart.yaml in k8s-deployment/phase5/helm/phase5-services/Chart.yaml
- [x] T025 [P] [US5] Create Helm values.yaml in k8s-deployment/phase5/helm/phase5-services/values.yaml
- [x] T026 [P] [US5] Create Helm values-minikube.yaml in k8s-deployment/phase5/helm/phase5-services/values-minikube.yaml
- [x] T027 [P] [US5] Create Helm values-oke.yaml in k8s-deployment/phase5/helm/phase5-services/values-oke.yaml

### Helm Templates (Recurring Tasks Service)

- [x] T028 [P] [US5] Create recurring-tasks deployment template in k8s-deployment/phase5/helm/phase5-services/templates/recurring-tasks-deployment.yaml
- [x] T029 [P] [US5] Create recurring-tasks service template in k8s-deployment/phase5/helm/phase5-services/templates/recurring-tasks-service.yaml

### Helm Templates (Reminder Service)

- [x] T030 [P] [US5] Create reminder deployment template in k8s-deployment/phase5/helm/phase5-services/templates/reminder-deployment.yaml
- [x] T031 [P] [US5] Create reminder service template in k8s-deployment/phase5/helm/phase5-services/templates/reminder-service.yaml

### Helm Templates (Notification Service)

- [x] T032 [P] [US5] Create notification deployment template in k8s-deployment/phase5/helm/phase5-services/templates/notification-deployment.yaml
- [x] T033 [P] [US5] Create notification service template in k8s-deployment/phase5/helm/phase5-services/templates/notification-service.yaml

### Helm Templates (Audit Service)

- [x] T034 [P] [US5] Create audit deployment template in k8s-deployment/phase5/helm/phase5-services/templates/audit-deployment.yaml
- [x] T035 [P] [US5] Create audit service template in k8s-deployment/phase5/helm/phase5-services/templates/audit-service.yaml

### Helm Templates (Shared Resources)

- [x] T036 [P] [US5] Create Dapr components template in k8s-deployment/phase5/helm/phase5-services/templates/dapr-components.yaml
- [x] T037 [P] [US5] Create ConfigMaps template in k8s-deployment/phase5/helm/phase5-services/templates/configmaps.yaml
- [x] T038 [P] [US5] Create Secrets template in k8s-deployment/phase5/helm/phase5-services/templates/secrets.yaml

### CI/CD Pipeline

- [x] T039 [US5] Create GitHub Actions workflow in .github/workflows/phase5-deploy.yaml

### Deployment Documentation

- [x] T040 [P] [US5] Create Minikube setup guide in k8s-deployment/phase5/docs/minikube-setup.md
- [x] T041 [P] [US5] Create Oracle OKE setup guide in k8s-deployment/phase5/docs/oke-setup.md
- [x] T042 [P] [US5] Create troubleshooting guide in k8s-deployment/phase5/docs/troubleshooting.md
- [x] T043 [US5] Create Helm chart README in k8s-deployment/phase5/helm/README.md

**Checkpoint**: At this point, User Story 5 should be fully functional - CI/CD pipeline can deploy all services

---

## Phase 5: User Story 2 - Recurring Task Automation (Priority: P2)

**Goal**: Implement recurring tasks service that automatically creates task instances based on schedules

**Independent Test**: Create a recurring task definition, wait for scheduled time, and verify new task instance is automatically created

### Service Structure

- [x] T044 [P] [US2] Create recurring-tasks service directory structure in services/recurring-tasks/
- [x] T045 [P] [US2] Create Dockerfile in services/recurring-tasks/Dockerfile
- [x] T046 [P] [US2] Create requirements.txt in services/recurring-tasks/requirements.txt
- [x] T047 [P] [US2] Create .dockerignore in services/recurring-tasks/.dockerignore

### Service Implementation

- [x] T048 [P] [US2] Create configuration module in services/recurring-tasks/config.py
- [x] T049 [P] [US2] Create SQLModel models in services/recurring-tasks/models.py
- [x] T050 [US2] Create APScheduler integration in services/recurring-tasks/scheduler.py
- [x] T051 [US2] Create Kafka consumer (via Dapr) in services/recurring-tasks/consumer.py
- [x] T052 [US2] Create FastAPI main application in services/recurring-tasks/main.py
- [x] T053 [US2] Create health check endpoints in services/recurring-tasks/health.py

### Service Documentation

- [x] T054 [US2] Create service README in services/recurring-tasks/README.md

**Checkpoint**: At this point, User Story 2 should be fully functional - recurring tasks are automatically created

---

## Phase 6: User Story 3 - Task Reminder Notifications (Priority: P3)

**Goal**: Implement reminder and notification services for upcoming and overdue tasks

**Independent Test**: Create a task with due date, wait until reminder time, and verify notification is delivered

### Reminder Service Structure

- [x] T055 [P] [US3] Create reminder service directory structure in services/reminder/
- [x] T056 [P] [US3] Create Dockerfile in services/reminder/Dockerfile
- [x] T057 [P] [US3] Create requirements.txt in services/reminder/requirements.txt
- [x] T058 [P] [US3] Create .dockerignore in services/reminder/.dockerignore

### Reminder Service Implementation

- [x] T059 [P] [US3] Create configuration module in services/reminder/config.py
- [x] T060 [P] [US3] Create SQLModel models in services/reminder/models.py
- [x] T061 [US3] Create Dapr Jobs API integration in services/reminder/jobs.py
- [x] T062 [US3] Create FastAPI main application in services/reminder/main.py
- [x] T063 [US3] Create health check endpoints in services/reminder/health.py
- [x] T064 [US3] Create service README in services/reminder/README.md

### Notification Service Structure

- [x] T065 [P] [US3] Create notification service directory structure in services/notification/
- [x] T066 [P] [US3] Create Dockerfile in services/notification/Dockerfile
- [x] T067 [P] [US3] Create requirements.txt in services/notification/requirements.txt
- [x] T068 [P] [US3] Create .dockerignore in services/notification/.dockerignore

### Notification Service Implementation

- [x] T069 [P] [US3] Create configuration module in services/notification/config.py
- [x] T070 [P] [US3] Create SQLModel models in services/notification/models.py
- [x] T071 [US3] Create Kafka consumer (via Dapr) in services/notification/consumer.py
- [x] T072 [US3] Create notification delivery channels in services/notification/channels.py
- [x] T073 [US3] Create FastAPI main application in services/notification/main.py
- [x] T074 [US3] Create health check endpoints in services/notification/health.py
- [x] T075 [US3] Create service README in services/notification/README.md

**Checkpoint**: At this point, User Story 3 should be fully functional - reminders and notifications are delivered

---

## Phase 7: User Story 4 - Audit Logging and Compliance (Priority: P4)

**Goal**: Implement audit service that logs all task operations in an immutable audit trail

**Independent Test**: Perform task operations and verify audit log entries are created with complete metadata

### Service Structure

- [ ] T076 [P] [US4] Create audit service directory structure in services/audit/
- [ ] T077 [P] [US4] Create Dockerfile in services/audit/Dockerfile
- [ ] T078 [P] [US4] Create requirements.txt in services/audit/requirements.txt
- [ ] T079 [P] [US4] Create .dockerignore in services/audit/.dockerignore

### Service Implementation

- [ ] T080 [P] [US4] Create configuration module in services/audit/config.py
- [ ] T081 [P] [US4] Create SQLModel models in services/audit/models.py
- [ ] T082 [US4] Create Kafka consumer (via Dapr) in services/audit/consumer.py
- [ ] T083 [US4] Create audit log query API in services/audit/query.py
- [ ] T084 [US4] Create FastAPI main application in services/audit/main.py
- [ ] T085 [US4] Create health check endpoints in services/audit/health.py

### Service Documentation

- [ ] T086 [US4] Create service README in services/audit/README.md

**Checkpoint**: At this point, User Story 4 should be fully functional - all operations are audited

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Documentation, architecture diagrams, and operational guides

- [x] T087 [P] Create system architecture diagram in docs/phase5/architecture.md
- [x] T088 [P] Create event flow diagrams in docs/phase5/event-flows.md
- [x] T089 [P] Create operational runbook in docs/phase5/runbook.md
- [x] T090 Create main Phase V README in k8s-deployment/phase5/README.md

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational - Must complete before other services (provides events)
- **User Story 5 (Phase 4)**: Depends on Foundational - Can run in parallel with US1
- **User Story 2 (Phase 5)**: Depends on US1 (needs events) and US5 (needs deployment)
- **User Story 3 (Phase 6)**: Depends on US1 (needs events) and US5 (needs deployment)
- **User Story 4 (Phase 7)**: Depends on US1 (needs events) and US5 (needs deployment)
- **Polish (Phase 8)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Foundation - No dependencies on other stories
- **User Story 5 (P1)**: Infrastructure - No dependencies on other stories (can run parallel with US1)
- **User Story 2 (P2)**: Depends on US1 (event publishing) and US5 (deployment)
- **User Story 3 (P3)**: Depends on US1 (event publishing) and US5 (deployment)
- **User Story 4 (P4)**: Depends on US1 (event publishing) and US5 (deployment)

### Critical Path

```
Setup (Phase 1)
    ↓
Foundational (Phase 2) - Database migrations, Dapr components, secrets
    ↓
    ├─→ US1: Event Publishing (Phase 3) ←─ CRITICAL PATH
    │       ↓
    └─→ US5: Deployment (Phase 4) ←─ CRITICAL PATH
            ↓
    ┌───────┴───────┬───────────┐
    ↓               ↓           ↓
US2: Recurring  US3: Reminders  US4: Audit
(Phase 5)       (Phase 6)       (Phase 7)
    └───────┬───────┴───────────┘
            ↓
    Polish (Phase 8)
```

### Parallel Opportunities

**Within Setup Phase (Phase 1)**:
- All directory creation tasks (T002-T006) can run in parallel

**Within Foundational Phase (Phase 2)**:
- All database migrations (T007-T011) can run in parallel
- All Dapr components (T012-T014) can run in parallel
- Secret templates (T016-T017) can run in parallel

**Within US1 Phase (Phase 3)**:
- Event schemas and publisher (T018-T019) can run in parallel

**Within US5 Phase (Phase 4)**:
- All Helm values files (T025-T027) can run in parallel
- All service deployment templates can run in parallel within their groups
- All documentation files (T040-T042) can run in parallel

**Within US2 Phase (Phase 5)**:
- Service structure files (T044-T047) can run in parallel
- Config and models (T048-T049) can run in parallel

**Within US3 Phase (Phase 6)**:
- Reminder service structure (T055-T058) can run in parallel
- Notification service structure (T065-T068) can run in parallel
- Config and models within each service can run in parallel

**Within US4 Phase (Phase 7)**:
- Service structure files (T076-T079) can run in parallel
- Config and models (T080-T081) can run in parallel

**Within Polish Phase (Phase 8)**:
- All documentation files (T087-T089) can run in parallel

**Cross-Phase Parallelism**:
- US1 (Event Publishing) and US5 (Deployment) can run in parallel after Foundational phase
- US2, US3, US4 can run in parallel after US1 and US5 are complete

---

## Parallel Example: Foundational Phase

```bash
# Launch all database migrations together:
Task T007: Create migration 001_recurring_tasks_table.py
Task T008: Create migration 002_extend_tasks_table.py
Task T009: Create migration 003_reminder_schedules_table.py
Task T010: Create migration 004_notifications_table.py
Task T011: Create migration 005_audit_log_entries_table.py

# Launch all Dapr components together:
Task T012: Create Dapr Kafka pubsub component
Task T013: Create Dapr PostgreSQL state store component
Task T014: Create Dapr Kubernetes secrets component
```

---

## Implementation Strategy

### MVP First (User Stories 1 + 5 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (Event Publishing)
4. Complete Phase 4: User Story 5 (Deployment)
5. **STOP and VALIDATE**: Test event publishing and deployment independently
6. Deploy to Minikube and verify events are published

**MVP Deliverable**: Existing backend publishes events to Kafka, deployable via CI/CD

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 + 5 → Test independently → Deploy (MVP!)
3. Add User Story 2 → Test independently → Deploy (Recurring tasks)
4. Add User Story 3 → Test independently → Deploy (Reminders + Notifications)
5. Add User Story 4 → Test independently → Deploy (Audit logging)
6. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (Event Publishing)
   - Developer B: User Story 5 (Deployment)
3. Once US1 + US5 complete:
   - Developer A: User Story 2 (Recurring Tasks)
   - Developer B: User Story 3 (Reminders + Notifications)
   - Developer C: User Story 4 (Audit Logging)
4. Stories complete and integrate independently

---

## Notes

- **[P] tasks**: Different files, no dependencies - can run in parallel
- **[Story] label**: Maps task to specific user story for traceability
- **Each user story**: Independently completable and testable
- **Additive only**: All tasks create new files, no modifications to existing files
- **Small tasks**: Each task creates 1-3 related files
- **Error-proof**: Clear file paths and descriptions for each task
- **Commit strategy**: Commit after each phase or logical group of tasks
- **Stop at checkpoints**: Validate story independently before proceeding
- **Constitutional compliance**: All tasks follow non-destructive integration principle

---

**Total Tasks**: 90 tasks
**Task Breakdown by User Story**:
- Setup: 6 tasks
- Foundational: 11 tasks
- US1 (Event Publishing): 6 tasks
- US5 (Deployment): 20 tasks
- US2 (Recurring Tasks): 11 tasks
- US3 (Reminders + Notifications): 21 tasks
- US4 (Audit Logging): 11 tasks
- Polish: 4 tasks

**Parallel Opportunities**: 50+ tasks can run in parallel (marked with [P])
**MVP Scope**: Phases 1-4 (43 tasks) - Event publishing + Deployment infrastructure
**Full Feature**: All 90 tasks
