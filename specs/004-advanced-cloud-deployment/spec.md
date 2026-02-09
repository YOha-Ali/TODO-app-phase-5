# Feature Specification: Phase V - Advanced Cloud Deployment

**Feature Branch**: `004-advanced-cloud-deployment`
**Created**: 2026-02-09
**Status**: Draft
**Input**: User description: "Create a full specification for Phase V: Advanced Cloud Deployment with recurring tasks, reminders, notifications, audit logging, Dapr integration, Kafka event streaming, and CI/CD pipelines for Oracle OKE and local Minikube deployment."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Event-Driven Task State Management (Priority: P1)

As a system operator, I want the existing task management system to publish domain events whenever tasks are created, updated, completed, or deleted, so that other services can react to task state changes without tight coupling.

**Why this priority**: This is the foundational capability that enables all other advanced features. Without event publishing from the existing backend, the new microservices (recurring tasks, reminders, notifications, audit logging) cannot function. This must be implemented first as it's a prerequisite for all other user stories.

**Independent Test**: Can be fully tested by creating/updating/deleting tasks through the existing web UI and verifying that corresponding events are published to Kafka topics. Success is measured by event delivery confirmation without any changes to existing UI or API behavior.

**Acceptance Scenarios**:

1. **Given** a user creates a new task through the existing web interface, **When** the task is saved to the database, **Then** a `task.created` event is published to Kafka containing task details (ID, description, user ID, creation timestamp).
2. **Given** a user marks a task as complete, **When** the task status is updated, **Then** a `task.completed` event is published to Kafka with task ID and completion timestamp.
3. **Given** a user updates a task description, **When** the task is saved, **Then** a `task.updated` event is published to Kafka with old and new values.
4. **Given** a user deletes a task, **When** the deletion is confirmed, **Then** a `task.deleted` event is published to Kafka with task ID and deletion timestamp.
5. **Given** the event publishing mechanism fails, **When** a task operation occurs, **Then** the existing task operation completes successfully (event publishing does not block core functionality).

---

### User Story 2 - Recurring Task Automation (Priority: P2)

As a user, I want to create tasks that automatically recur on a schedule (daily, weekly, monthly), so that I don't have to manually recreate repetitive tasks.

**Why this priority**: Recurring tasks are a core advanced feature that significantly improves user productivity for repetitive workflows. This is the primary value-add of Phase V and should be implemented after the event infrastructure is in place.

**Independent Test**: Can be fully tested by creating a recurring task definition (e.g., "Daily standup at 9 AM"), waiting for the scheduled time, and verifying that a new task instance is automatically created in the user's task list. Success is measured by automatic task creation without user intervention.

**Acceptance Scenarios**:

1. **Given** a user creates a recurring task with daily frequency, **When** the scheduled time arrives each day, **Then** a new task instance is automatically created in the user's task list.
2. **Given** a user creates a recurring task with weekly frequency (e.g., every Monday), **When** Monday arrives, **Then** a new task instance is created.
3. **Given** a recurring task has an end date, **When** the end date is reached, **Then** no more task instances are created after that date.
4. **Given** a user completes a recurring task instance, **When** the task is marked complete, **Then** the completion does not affect future recurring instances (they continue to be created on schedule).
5. **Given** a user deletes a recurring task definition, **When** the deletion is confirmed, **Then** no future instances are created, but existing instances remain in the task list.
6. **Given** a recurring task is scheduled to be created, **When** the system is temporarily unavailable, **Then** the missed task instance is created when the system recovers (no tasks are lost).

---

### User Story 3 - Task Reminder Notifications (Priority: P3)

As a user, I want to receive notifications for upcoming tasks and overdue tasks, so that I stay on top of my responsibilities and don't miss important deadlines.

**Why this priority**: Reminders enhance user engagement and task completion rates. This builds on recurring tasks (P2) and provides proactive value. It's prioritized after recurring tasks because reminders are most valuable when users have due dates and recurring tasks to be reminded about.

**Independent Test**: Can be fully tested by creating a task with a due date, waiting until the reminder time (e.g., 1 hour before due), and verifying that a notification is delivered to the user. Success is measured by timely notification delivery without requiring user action.

**Acceptance Scenarios**:

1. **Given** a user creates a task with a due date, **When** the reminder time is reached (e.g., 1 hour before due), **Then** the user receives a notification about the upcoming task.
2. **Given** a task becomes overdue (current time passes the due date), **When** the overdue check runs, **Then** the user receives an overdue task notification.
3. **Given** a user completes a task before the reminder time, **When** the reminder time arrives, **Then** no reminder notification is sent (completed tasks don't trigger reminders).
4. **Given** a user has multiple tasks with reminders at the same time, **When** the reminder time arrives, **Then** the user receives a single consolidated notification listing all upcoming tasks.
5. **Given** a user has disabled notifications in their preferences, **When** a reminder time arrives, **Then** no notification is sent (respects user preferences).
6. **Given** the notification service is temporarily unavailable, **When** it recovers, **Then** critical overdue notifications are sent (with indication that they were delayed), but past reminder notifications are skipped (no spam).

---

### User Story 4 - Audit Logging and Compliance (Priority: P4)

As a system administrator, I want all task operations and system events to be logged in an immutable audit trail, so that I can track user activity, troubleshoot issues, and meet compliance requirements.

**Why this priority**: Audit logging is important for observability and compliance but doesn't directly impact user-facing functionality. It can be implemented last as it consumes events without affecting other services. It's valuable for production operations but not critical for initial feature rollout.

**Independent Test**: Can be fully tested by performing various task operations (create, update, delete) and verifying that corresponding audit log entries are created with complete metadata (user ID, timestamp, action, before/after state). Success is measured by complete and accurate audit trail without impacting task operation performance.

**Acceptance Scenarios**:

1. **Given** any task operation occurs (create, update, delete, complete), **When** the operation completes, **Then** an audit log entry is created with user ID, timestamp, action type, and task details.
2. **Given** a user views their task list, **When** the view operation completes, **Then** a read audit log entry is created (for compliance tracking).
3. **Given** an audit log entry is created, **When** any user or system attempts to modify it, **Then** the modification is rejected (audit logs are immutable).
4. **Given** audit logs accumulate over time, **When** the retention period expires (e.g., 90 days), **Then** old audit logs are archived or deleted according to retention policy.
5. **Given** an administrator needs to investigate an issue, **When** they query audit logs by user ID or time range, **Then** relevant audit entries are returned within 5 seconds.
6. **Given** the audit logging service is temporarily unavailable, **When** events occur, **Then** events are queued and processed when the service recovers (no audit data is lost).

---

### User Story 5 - Cloud Deployment Automation (Priority: P1)

As a DevOps engineer, I want automated CI/CD pipelines that deploy all services to Oracle OKE (cloud) and Minikube (local) without modifying existing infrastructure, so that deployments are consistent, repeatable, and safe.

**Why this priority**: Deployment automation is critical infrastructure that enables all other features to be deployed and tested. This is a P1 priority alongside event-driven task management because without deployment automation, the new microservices cannot be reliably deployed to production or local environments.

**Independent Test**: Can be fully tested by triggering a CI/CD pipeline (e.g., via git push), waiting for the pipeline to complete, and verifying that all new services are deployed to the target environment (Minikube or OKE) without any changes to existing deployments. Success is measured by successful deployment with zero downtime for existing services.

**Acceptance Scenarios**:

1. **Given** a developer pushes code to the feature branch, **When** the CI pipeline runs, **Then** all new microservices are built, tested, and containerized without touching existing services.
2. **Given** the CI pipeline completes successfully, **When** the CD pipeline deploys to Minikube (local), **Then** all new services are deployed in new namespaces or with new labels, and existing services continue running unchanged.
3. **Given** the CD pipeline deploys to Oracle OKE (cloud), **When** the deployment completes, **Then** all new services are running within Oracle OKE free tier resource limits (CPU, memory, storage).
4. **Given** a deployment fails health checks, **When** the failure is detected, **Then** the deployment is automatically rolled back, and existing services remain unaffected.
5. **Given** Dapr components need to be deployed, **When** the CD pipeline runs, **Then** Dapr sidecars and components are deployed as new resources without modifying existing Helm charts.
6. **Given** Kafka/Redpanda Cloud connection is required, **When** services are deployed, **Then** connection credentials are securely injected via Dapr secrets component (no hardcoded credentials).

---

### Edge Cases

- What happens when Kafka/Redpanda Cloud is temporarily unavailable? (Events should be queued locally and retried; existing task operations should not be blocked)
- How does the system handle clock skew or timezone differences for recurring tasks and reminders? (All timestamps should be stored in UTC; recurring task schedules should respect user's timezone preference)
- What happens when a recurring task schedule overlaps with an existing incomplete task instance? (System should skip creating a duplicate instance if the previous instance is still incomplete, or create a new instance based on configuration)
- How does the system handle a user deleting their account while recurring tasks are scheduled? (All recurring task definitions and scheduled jobs for that user should be cancelled; existing task instances should be deleted or archived based on data retention policy)
- What happens when the reminder service tries to send a notification but the user's notification endpoint is unreachable? (Retry with exponential backoff; after max retries, log the failure and move on; don't block other notifications)
- How does the system handle deployment failures in the middle of a multi-service rollout? (Each service should be deployed independently with health checks; failed services should roll back without affecting successfully deployed services)
- What happens when Oracle OKE free tier resource limits are exceeded? (Deployment should fail with clear error message indicating resource limit; no partial deployments that could incur costs)
- How does the system handle Dapr component configuration changes? (New Dapr components should be deployed as separate resources; existing components should not be modified; services should reference the correct component version)

## Requirements *(mandatory)*

### Functional Requirements

#### Event Publishing (User Story 1)

- **FR-001**: System MUST publish a domain event to Kafka whenever a task is created, containing task ID, description, user ID, and creation timestamp.
- **FR-002**: System MUST publish a domain event to Kafka whenever a task is updated, containing task ID, changed fields, old values, new values, and update timestamp.
- **FR-003**: System MUST publish a domain event to Kafka whenever a task is marked complete or incomplete, containing task ID, completion status, and timestamp.
- **FR-004**: System MUST publish a domain event to Kafka whenever a task is deleted, containing task ID, user ID, and deletion timestamp.
- **FR-005**: Event publishing MUST NOT block or delay existing task operations; if event publishing fails, the task operation MUST still complete successfully.
- **FR-006**: All events MUST be published through Dapr pubsub component (not direct Kafka client) to maintain abstraction and portability.
- **FR-007**: Event publishing MUST be added to existing backend code without modifying existing API endpoints, database schemas, or frontend code.

#### Recurring Tasks (User Story 2)

- **FR-008**: Users MUST be able to define recurring task templates with frequency options: daily, weekly (specific days), monthly (specific date), and custom cron expressions.
- **FR-009**: Recurring task definitions MUST include: template description, frequency/schedule, start date, optional end date, and user ID.
- **FR-010**: System MUST automatically create new task instances based on recurring task schedules without user intervention.
- **FR-011**: Completing or deleting a recurring task instance MUST NOT affect the recurring task definition or future instances.
- **FR-012**: Deleting a recurring task definition MUST stop future instance creation but MUST NOT delete existing task instances.
- **FR-013**: System MUST handle missed schedules (e.g., due to downtime) by creating missed task instances when the system recovers, up to a maximum lookback period (e.g., 7 days).
- **FR-014**: Recurring task logic MUST be implemented as a separate microservice that consumes task events and publishes new task creation requests.

#### Reminders and Notifications (User Story 3)

- **FR-015**: Users MUST be able to set due dates on tasks (date and optional time).
- **FR-016**: System MUST send reminder notifications at configurable intervals before the due date (default: 1 hour before, 1 day before).
- **FR-017**: System MUST send overdue notifications for tasks that pass their due date without being completed.
- **FR-018**: Users MUST be able to enable/disable notifications in their preferences.
- **FR-019**: Reminder service MUST use Dapr Jobs API for scheduling reminder checks (not custom cron jobs).
- **FR-020**: Notification service MUST consume reminder events from Kafka and deliver notifications through available channels (initially: in-app notifications; future: email, SMS).
- **FR-021**: System MUST NOT send reminder notifications for tasks that are already completed.
- **FR-022**: Reminder and notification services MUST be implemented as separate microservices.

#### Audit Logging (User Story 4)

- **FR-023**: System MUST create audit log entries for all task operations: create, read, update, delete, complete.
- **FR-024**: Audit log entries MUST include: event ID, timestamp, user ID, action type, resource ID (task ID), before state, after state, and IP address.
- **FR-025**: Audit logs MUST be immutable; once created, they cannot be modified or deleted (except by automated retention policy).
- **FR-026**: Audit logging service MUST consume all task events from Kafka and persist them to an audit log store.
- **FR-027**: System MUST support querying audit logs by user ID, time range, action type, and resource ID.
- **FR-028**: Audit logs MUST be retained for a minimum of 90 days before archival or deletion.
- **FR-029**: Audit logging service MUST be implemented as a separate microservice.

#### Deployment and Infrastructure (User Story 5)

- **FR-030**: All new microservices MUST be deployed as separate containers with independent scaling and lifecycle management.
- **FR-031**: All new microservices MUST have health check endpoints (liveness and readiness probes) for Kubernetes orchestration.
- **FR-032**: All new microservices MUST define resource requests and limits to prevent resource exhaustion.
- **FR-033**: All new Kubernetes manifests and Helm charts MUST be created in new directories (e.g., `k8s-deployment/phase5/`) without modifying existing deployment files.
- **FR-034**: Dapr components (pubsub, state store, secrets) MUST be deployed as new resources without modifying existing Dapr configurations.
- **FR-035**: CI/CD pipelines MUST build, test, and deploy all new services without touching existing CI/CD workflows.
- **FR-036**: Deployments to Oracle OKE MUST stay within free tier limits: 2 OCPU, 12 GB RAM total across all services.
- **FR-037**: Kafka integration MUST use Redpanda Cloud free tier: 10 GB storage, 10 MB/s throughput.
- **FR-038**: Local deployments MUST work on existing Minikube setup without requiring additional infrastructure components.
- **FR-039**: All secrets (Kafka credentials, database passwords) MUST be managed through Dapr secrets component, not hardcoded or stored in plain text.

#### Non-Functional Requirements

- **NFR-001**: Event publishing latency MUST be under 100ms (p95) to avoid impacting task operation response times.
- **NFR-002**: Recurring task instances MUST be created within 5 minutes of their scheduled time under normal conditions.
- **NFR-003**: Reminder notifications MUST be delivered within 2 minutes of the scheduled reminder time.
- **NFR-004**: Audit log writes MUST NOT impact task operation performance; audit logging is asynchronous.
- **NFR-005**: All new microservices MUST start up and pass health checks within 30 seconds.
- **NFR-006**: System MUST handle at least 100 concurrent users performing task operations without degradation.
- **NFR-007**: All new services MUST be stateless or use Dapr state store for state management (no local file storage).

### Key Entities

- **Task Event**: Represents a domain event published when a task state changes. Attributes: event ID, event type (created/updated/completed/deleted), task ID, user ID, timestamp, payload (task details).

- **Recurring Task Definition**: Represents a template for automatically creating recurring tasks. Attributes: definition ID, user ID, template description, frequency/schedule (cron expression), start date, end date (optional), active status, creation timestamp.

- **Task Instance**: Represents an individual task created from a recurring task definition. Attributes: task ID (references existing Task entity), recurring definition ID (optional, null for non-recurring tasks), instance number, creation timestamp.

- **Reminder Schedule**: Represents a scheduled reminder for a task with a due date. Attributes: reminder ID, task ID, user ID, due date, reminder times (array of offsets before due date), notification status (pending/sent/failed), creation timestamp.

- **Notification**: Represents a notification to be delivered to a user. Attributes: notification ID, user ID, notification type (reminder/overdue), task ID, message content, delivery status (pending/sent/failed), delivery timestamp, retry count.

- **Audit Log Entry**: Represents an immutable record of a system event. Attributes: entry ID, timestamp, user ID, action type, resource type (task), resource ID, before state (JSON), after state (JSON), IP address, user agent.

- **Dapr Component Configuration**: Represents configuration for Dapr building blocks. Attributes: component name, component type (pubsub/state/secrets), version, configuration parameters (connection strings, topic names, etc.).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Existing task operations (create, update, delete, complete) continue to function with no performance degradation (response time remains under 500ms for 99% of requests).

- **SC-002**: Task events are successfully published to Kafka for 99.9% of task operations, with event publishing failures not blocking task operations.

- **SC-003**: Recurring task instances are created within 5 minutes of their scheduled time for 95% of recurring tasks under normal system load.

- **SC-004**: Users with recurring tasks enabled report a 40% reduction in time spent on repetitive task creation (measured via user surveys or usage analytics).

- **SC-005**: Reminder notifications are delivered within 2 minutes of the scheduled reminder time for 95% of reminders.

- **SC-006**: Users who enable reminders show a 25% improvement in on-time task completion rate (tasks completed before due date).

- **SC-007**: Audit logs capture 100% of task operations with complete metadata, with no data loss even during system failures.

- **SC-008**: Audit log queries return results within 5 seconds for 95% of queries (time range up to 30 days).

- **SC-009**: CI/CD pipeline successfully deploys all new services to Minikube (local) and Oracle OKE (cloud) with zero downtime for existing services.

- **SC-010**: Deployments to Oracle OKE stay within free tier resource limits (2 OCPU, 12 GB RAM) with all services running and passing health checks.

- **SC-011**: All new microservices achieve 99% uptime over a 30-day period in production (Oracle OKE).

- **SC-012**: System handles 100 concurrent users performing task operations with all advanced features enabled (recurring tasks, reminders, audit logging) without performance degradation.

- **SC-013**: No existing files (Kubernetes manifests, Helm charts, Dockerfiles, frontend code, backend API endpoints) are modified during Phase V implementation (verified via git diff showing only additions).

- **SC-014**: All new services successfully integrate with Dapr components (pubsub, state, secrets) and Kafka/Redpanda Cloud with 99.9% message delivery success rate.

## Assumptions

- **Assumption 1**: The existing backend (Phase II) has a clear extension point where event publishing logic can be added without modifying existing API endpoint handlers (e.g., service layer, repository layer, or event hooks).

- **Assumption 2**: Users will access notifications through the existing web UI initially; external notification channels (email, SMS) are out of scope for Phase V but the notification service should be designed to support them in future phases.

- **Assumption 3**: The existing database (Neon Serverless PostgreSQL) can be extended with new tables for recurring task definitions, reminder schedules, and audit logs without impacting existing task and user tables.

- **Assumption 4**: Oracle OKE free tier provides sufficient resources (2 OCPU, 12 GB RAM) to run the existing services plus 4 new microservices with reasonable resource limits (e.g., 0.25 CPU, 512 MB RAM per new service).

- **Assumption 5**: Redpanda Cloud free tier (10 GB storage, 10 MB/s throughput) is sufficient for the expected event volume (estimated: 1000 task operations per day = ~1 MB/day of events).

- **Assumption 6**: The existing Minikube setup has sufficient resources (CPU, memory) to run additional microservices and Dapr sidecars for local development and testing.

- **Assumption 7**: Users will configure recurring tasks through a new UI section that will be added in a future phase; for Phase V, recurring task definitions can be created via API or database seeding for testing purposes.

- **Assumption 8**: The existing authentication mechanism (Better Auth with JWT) can be reused by new microservices for user identification without requiring changes to the auth system.

- **Assumption 9**: Network connectivity between Oracle OKE and Redpanda Cloud is reliable and has acceptable latency (under 100ms) for event publishing and consumption.

- **Assumption 10**: The existing backend codebase is structured in a way that allows adding new modules or packages for event publishing without violating the non-destructive integration principle.

## Out of Scope

The following items are explicitly **out of scope** for Phase V and should not be included in the implementation:

- **UI Changes**: No modifications to the existing Next.js frontend. Recurring task management UI, notification preferences UI, and audit log viewer UI will be added in a future phase.

- **Email/SMS Notifications**: External notification channels are out of scope. The notification service will support in-app notifications only; email and SMS integration will be added in a future phase.

- **Advanced Scheduling**: Complex recurring patterns (e.g., "every 2nd Tuesday of the month", "every weekday except holidays") are out of scope. Phase V supports basic frequencies: daily, weekly, monthly, and custom cron expressions.

- **Notification Preferences**: Granular notification settings (e.g., "remind me 2 hours before for work tasks, 1 day before for personal tasks") are out of scope. Phase V uses system-wide default reminder intervals.

- **Audit Log Analytics**: Advanced analytics, dashboards, or reporting on audit logs are out of scope. Phase V provides basic query capabilities only.

- **Multi-Tenancy**: Tenant isolation, tenant-specific configurations, or multi-tenant deployment models are out of scope. Phase V assumes single-tenant deployment.

- **Data Migration**: Migrating existing tasks to recurring task definitions or backfilling audit logs for historical data is out of scope.

- **Performance Optimization**: Advanced performance tuning, caching strategies, or database indexing optimizations are out of scope unless required to meet the success criteria.

- **Monitoring and Alerting**: Production monitoring dashboards, alerting rules, and observability tooling (Prometheus, Grafana) are out of scope. Phase V includes basic health checks and logging only.

- **Disaster Recovery**: Backup strategies, disaster recovery procedures, or multi-region deployments are out of scope.

- **Load Testing**: Formal load testing and capacity planning are out of scope. Success criteria define expected performance under normal load (100 concurrent users).

- **Security Hardening**: Advanced security measures (rate limiting, DDoS protection, penetration testing) are out of scope beyond basic authentication and secrets management.
