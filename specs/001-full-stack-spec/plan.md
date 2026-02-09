# Implementation Plan: Align Task Model to 'title' and Fix 422 Error

**Branch**: `001-full-stack-spec` | **Date**: 2026-01-06 | **Spec**: [spec.md](spec.md)
**Input**: User request to fix "422 Unprocessable Content" error by strictly removing 'description' field logic and using 'title'.

## Summary

This plan addresses the "422 Unprocessable Content" error by strictly enforcing a simplified `Task` data model across the entire application stack. The core change involves renaming the single text field in the `Task` entity from `description` to `title` (and ensuring `is_complete` remains). This will be applied to the backend model, API, services, and all relevant frontend components and hooks. The goal is to eliminate any data format mismatches that could cause the 422 error and ensure consistent handling of task data.

## Technical Context

**Language/Version**: Python 3.11+, TypeScript (Next.js 16+)
**Primary Dependencies**: FastAPI, SQLModel, Next.js, React
**Storage**: SQLite
**Project Type**: Web application (monorepo)
**Constraints**: UI/UX theme must remain unchanged. Only `title` and `is_complete` for tasks.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [x] **Spec-Driven**: Plan addresses a bug and refines a feature defined in `spec.md`.
- [x] **Tech Stack**: Plan uses only prescribed technologies.
- [x] **Security**: Plan acknowledges the `user_id=1` testing constraint.
- [x] **Monorepo**: Plan respects the existing monorepo structure.
- [x] **Agentic Workflow**: Plan is being executed by the Gemini CLI.

## Project Structure

### Source Code (repository root)
```text
backend/
├── src/models/task.py
├── src/services/task_service.py
├── src/api/v1/endpoints/tasks.py
└── ...

frontend/
├── src/lib/api.ts
├── src/hooks/use-tasks.ts
├── src/components/task-list.tsx
├── src/app/dashboard/page.tsx
└── ...
```

**Structure Decision**: This fix requires coordinated changes across the backend data model, services, API endpoints, and corresponding frontend API clients, hooks, and UI components.

## Complexity Tracking
(No violations)
