# Todo Phase 5 - Cloud-Native Event-Driven Constitution

<!--
Sync Impact Report:
- Version Change: 1.0.0 → 2.0.0 (MAJOR - fundamental architecture shift)
- Modified Principles: All principles redefined for cloud-native focus
- Added Sections: Technology Stack, Cloud Platform Constraints
- Removed Sections: None (template sections replaced with concrete content)
- Templates Status:
  ✅ plan-template.md - Constitution Check section will reference these principles
  ✅ spec-template.md - User stories must align with non-destructive, additive approach
  ✅ tasks-template.md - Tasks must follow additive implementation pattern
- Follow-up TODOs: None - all placeholders filled
-->

## Core Principles

### I. Non-Destructive Integration (NON-NEGOTIABLE)

**Rule**: NEVER modify or delete any existing files in the repository. All development MUST integrate into the existing folder structure without altering working configurations.

**Rationale**: Preserves working code and prevents regression. The existing frontend and backend are functional; new capabilities (Kafka, Dapr, Kubernetes) must be added alongside, not in place of, current implementations.

**Enforcement**:
- All file operations MUST be additive (create new files only)
- Existing UI/frontend code is off-limits
- Backend + Kafka + Dapr integration MUST NOT modify existing working configs
- Git diffs MUST show only additions, never deletions or modifications to existing files

### II. Cloud Platform Constraints (NON-NEGOTIABLE)

**Rule**: Use ONLY Oracle OKE (Always Free tier) OR Redpanda Cloud (Free tier) for cloud deployments. NO paid Azure services. Local deployment MUST use the existing Minikube + Helm setup.

**Rationale**: Cost control and infrastructure consistency. Free-tier constraints ensure the project remains accessible and prevents unexpected cloud bills.

**Enforcement**:
- All Kubernetes manifests target Oracle OKE free tier specifications
- Kafka/event streaming uses Redpanda Cloud free tier
- Local development uses existing Minikube + Helm (no new local infrastructure)
- Any cloud resource MUST be validated against free-tier limits before implementation

### III. Spec-Driven Workflow (NON-NEGOTIABLE)

**Rule**: Follow the Agentic Dev Stack workflow strictly: specs → plan → tasks → implementation. NO manual coding by the developer. All code MUST be generated and modified only by AI agents (Claude Code).

**Rationale**: Ensures consistency, traceability, and adherence to architectural decisions. Specs are the single source of truth; implementation follows documented design.

**Enforcement**:
- Every feature MUST have a spec.md before plan.md
- Every plan.md MUST exist before tasks.md
- Every task MUST reference its source spec/plan
- Implementation MUST NOT deviate from tasks.md
- Human role: review, approve, provide requirements—never write code directly

### IV. Additive Architecture (NON-NEGOTIABLE)

**Rule**: All code changes MUST be additive, never destructive. New features are added as new modules, services, or components without replacing existing functionality.

**Rationale**: Maintains backward compatibility and allows incremental feature rollout. Existing Phase II functionality (web app) continues to work while Phase V (cloud-native) capabilities are added.

**Enforcement**:
- New Kubernetes manifests go in new directories (e.g., `k8s-deployment/phase5/`)
- New backend services are separate modules (e.g., `backend/services/events/`)
- Dapr components are new sidecar configurations, not replacements
- CI/CD pipelines are new workflows, not modifications to existing ones

### V. Advanced Features Only

**Rule**: Focus exclusively on advanced, cloud-native capabilities: recurring tasks, due dates, reminders, event-driven architecture (Kafka), Dapr (pubsub/state/invoke/secrets), and CI/CD. Basic CRUD is already implemented in Phase II.

**Rationale**: Phase V is about scaling and enhancing the existing application with distributed systems patterns, not rebuilding basic functionality.

**Enforcement**:
- Specs MUST NOT redefine basic task CRUD (already exists)
- New features MUST leverage event-driven patterns (Kafka/Dapr pubsub)
- State management MUST use Dapr state stores where appropriate
- Service-to-service calls MUST use Dapr service invocation
- Secrets MUST use Dapr secrets management
- All new features MUST have CI/CD pipeline definitions

### VI. Kubernetes-Native Design

**Rule**: All services MUST be designed for Kubernetes deployment with proper health checks, resource limits, and Helm chart configurations. Local development MUST mirror production Kubernetes environment using Minikube.

**Rationale**: Ensures production readiness and consistent behavior across local and cloud environments.

**Enforcement**:
- Every service MUST have liveness and readiness probes
- Every service MUST define resource requests and limits
- Every service MUST have a Helm chart (or be part of an umbrella chart)
- Helm charts MUST support both local (Minikube) and cloud (OKE) deployments
- Configuration MUST use ConfigMaps and Secrets, not hardcoded values

### VII. Event-Driven Communication

**Rule**: Inter-service communication for asynchronous operations MUST use Kafka/Redpanda via Dapr pubsub. Synchronous operations MAY use Dapr service invocation or direct HTTP with proper circuit breaking.

**Rationale**: Decouples services, enables scalability, and provides resilience through message queuing.

**Enforcement**:
- Task reminders MUST publish events to Kafka topics
- Recurring task scheduling MUST use event-driven triggers
- Task state changes SHOULD publish domain events
- All Kafka interactions MUST go through Dapr pubsub component
- Topic naming MUST follow convention: `todo.{domain}.{event}` (e.g., `todo.tasks.created`)

## Technology Stack

### Required Technologies

- **Frontend**: Next.js 16+ (App Router, TypeScript, Tailwind CSS) - EXISTING, DO NOT MODIFY
- **Backend**: Python FastAPI - EXISTING, extend with new services
- **ORM**: SQLModel - EXISTING
- **Database**: Neon Serverless PostgreSQL - EXISTING
- **Authentication**: Better Auth (JWT-based) - EXISTING
- **Event Streaming**: Kafka via Redpanda Cloud (Free tier)
- **Service Mesh**: Dapr (pubsub, state, service invocation, secrets)
- **Orchestration**: Kubernetes (Oracle OKE for cloud, Minikube for local)
- **Package Management**: Helm 3+
- **CI/CD**: GitHub Actions (or equivalent, targeting Kubernetes)

### Architecture Constraints

- **Monorepo Structure**: All code in single repository with clear boundaries
  - `frontend/` - Next.js application (DO NOT MODIFY)
  - `backend/` - FastAPI services (extend with new modules)
  - `k8s-deployment/` - Kubernetes manifests and Helm charts (add new charts)
  - `specs/` - Feature specifications
  - `.specify/` - SpecKit Plus templates and tooling

## Development Workflow

### Agentic Development Process

1. **Specification Phase** (`/sp.specify`):
   - User provides natural language feature description
   - AI generates comprehensive spec.md with user stories, requirements, success criteria
   - Spec MUST be reviewed and approved before proceeding

2. **Planning Phase** (`/sp.plan`):
   - AI analyzes spec and existing codebase
   - Generates plan.md with architecture decisions, data models, API contracts
   - Plan MUST pass Constitution Check (validates against these principles)
   - Plan MUST be reviewed and approved before proceeding

3. **Task Generation** (`/sp.tasks`):
   - AI generates tasks.md from plan and spec
   - Tasks organized by user story for independent implementation
   - Tasks MUST be additive (no modifications to existing files)
   - Tasks MUST include Kubernetes/Dapr/Kafka integration points

4. **Implementation Phase** (`/sp.implement`):
   - AI executes tasks in dependency order
   - Each task creates new files or adds new modules
   - Tests written first (if specified), implementation follows
   - Commits made after each logical task group

5. **Git Workflow** (`/sp.git.commit_pr`):
   - AI creates commits with descriptive messages
   - AI creates pull requests with summary and test plan
   - Human reviews and approves before merge

### Constitution Check (Required in Planning)

Every plan.md MUST include a Constitution Check section validating:

- ✅ No modifications to existing files (Principle I)
- ✅ Cloud platform uses only free tiers (Principle II)
- ✅ Spec → Plan → Tasks workflow followed (Principle III)
- ✅ All changes are additive (Principle IV)
- ✅ Focus on advanced features, not basic CRUD (Principle V)
- ✅ Kubernetes-native design with Helm charts (Principle VI)
- ✅ Event-driven patterns for async operations (Principle VII)

Any violations MUST be justified in the Complexity Tracking table with rationale.

## Governance

### Amendment Process

1. Constitution changes MUST be proposed via `/sp.constitution` command
2. Version MUST be incremented according to semantic versioning:
   - **MAJOR**: Backward-incompatible principle changes or removals
   - **MINOR**: New principles or material expansions
   - **PATCH**: Clarifications, wording fixes, non-semantic refinements
3. All dependent templates (plan, spec, tasks) MUST be reviewed for consistency
4. Sync Impact Report MUST be generated and prepended to constitution file
5. Prompt History Record (PHR) MUST be created documenting the change

### Compliance

- All specs, plans, and tasks MUST comply with these principles
- AI agents MUST validate compliance before proceeding to next phase
- Human reviewers MUST verify constitutional compliance in PR reviews
- Violations MUST be documented and justified, or the work MUST be rejected

### Complexity Justification

Any deviation from these principles MUST be documented in the plan.md Complexity Tracking table with:
- What principle is being violated
- Why the violation is necessary
- What simpler alternative was rejected and why

Unjustified complexity will be rejected during review.

### Living Document

This constitution is a living document. As the project evolves and new patterns emerge, principles may be refined. However, the core tenets—non-destructive integration, additive architecture, and spec-driven workflow—are foundational and MUST NOT be compromised.

**Version**: 2.0.0 | **Ratified**: 2026-01-01 | **Last Amended**: 2026-02-09
