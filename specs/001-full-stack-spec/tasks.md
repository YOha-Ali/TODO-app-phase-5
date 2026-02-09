# Tasks: Phase II Full-Stack Web Todo Application

**Input**: Design documents from `specs/001-full-stack-spec/`
**Prerequisites**: plan.md, spec.md, data-model.md, contracts/openapi.yaml, research.md, quickstart.md

**Tests**: Test tasks are NOT generated unless explicitly requested, or TDD approach is specified. The current prompt does not explicitly request test tasks.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story?] Description with file path`

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic monorepo structure

- [x] T001 Initialize monorepo structure with `backend/` and `frontend/` directories at the root.
- [x] T002 Configure backend project (Python, FastAPI) within `backend/` including `requirements.txt`.
- [x] T003 Configure frontend project (Next.js, TypeScript, Tailwind CSS) within `frontend/` including `package.json`.
- [x] T004 Create shared `.env.example` in root with placeholders for `SECRET_KEY`, `ALGORITHM`, `DATABASE_URL`, `NEXT_PUBLIC_API_URL`.

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T005 [P] Implement database connection and session management for SQLModel in `backend/src/database.py`. (Ref: `data-model.md`)
- [x] T006 [P] Implement base SQLModel User schema (`UserBase`, `UserCreate`, `UserInDB`, `User`) in `backend/src/models/user.py`. (Ref: `data-model.md`)
- [x] T007 [P] Implement base SQLModel Task schema (`TaskBase`, `TaskCreate`, `TaskInDB`, `Task`) in `backend/src/models/task.py`. (Ref: `data-model.md`)
- [x] T008 [P] Create initial Alembic migrations for User and Task tables in `backend/alembic/versions/`. (Ref: `data-model.md`)
- [x] T009 [P] Implement JWT utility functions (encoding, decoding, verification) in `backend/src/security.py`. (Ref: `spec.md` - API Security)
- [x] T010 Implement FastAPI main application instance and include API router in `backend/src/main.py`. (Ref: `spec.md` - API Functional Requirements)
- [x] T011 Setup global error handling for FastAPI application in `backend/src/main.py`.

## Phase 3: User Story 1 - User Account Management (P1)

**Goal**: Enable users to register, log in, and log out securely.

**Independent Test**: Simulate user registration, login with valid/invalid credentials, and logout, verifying session state and access control.

### Implementation for User Story 1

- [x] T012 [P] [US1] Implement user creation/registration service logic in `backend/src/services/user_service.py`. (Ref: `spec.md` - User Story 1, `data-model.md`)
- [x] T013 [P] [US1] Implement user authentication (password hashing, JWT token generation) service logic in `backend/src/services/auth_service.py`. (Ref: `spec.md` - User Story 1, `openapi.yaml`)
- [x] T014 [P] [US1] Create FastAPI endpoint for user registration (`POST /api/register`) in `backend/src/api/v1/endpoints/auth.py`. (Ref: `spec.md` - FR-API-003, `openapi.yaml`)
- [x] T015 [P] [US1] Create FastAPI endpoint for user login (`POST /api/login`) in `backend/src/api/v1/endpoints/auth.py`. (Ref: `spec.md` - FR-API-003, `openapi.yaml`)
- [x] T016 [P] [US1] Implement dependency for JWT token verification in `backend/src/dependencies.py`. (Ref: `spec.md` - FR-API-002, `openapi.yaml`)
- [x] T017 [P] [US1] Implement FastAPI endpoint for user logout (`POST /api/logout`) in `backend/src/api/v1/endpoints/auth.py`. (Ref: `spec.md` - FR-API-003, `openapi.yaml`)
- [x] T018 [P] [US1] Create Frontend Login page (`frontend/src/app/login/page.tsx`). (Ref: `spec.md` - UI Pages)
- [x] T019 [P] [US1] Create Frontend Signup page (`frontend/src/app/signup/page.tsx`). (Ref: `spec.md` - UI Pages)
- [x] T020 [P] [US1] Implement authentication forms component (`frontend/src/components/auth-forms.tsx`). (Ref: `spec.md` - UI Components)
- [x] T021 [P] [US1] Implement API client functions for user registration and login in `frontend/src/lib/api.ts`.
- [x] T022 [P] [US1] Implement client-side authentication flow (token storage, redirection) in `frontend/src/hooks/use-auth.ts`.

## Phase 4: User Story 2 - Task Management (CRUD Operations) (P1)

**Goal**: Enable logged-in users to create, view, update, toggle completion, and delete their own tasks.

**Independent Test**: A logged-in user creates, views, updates, toggles completion, and deletes their own tasks, verifying the state and display of tasks.

### Implementation for User Story 2

- [x] T023 [P] [US2] Implement task creation service logic in `backend/src/services/task_service.py`. (Ref: `spec.md` - User Story 2, `data-model.md`)
- [x] T024 [P] [US2] Implement task retrieval (list and by ID) service logic in `backend/src/services/task_service.py`. (Ref: `spec.md` - User Story 2, `data-model.md`)
- [x] T025 [P] [US2] Implement task update service logic (including `is_complete` toggle) in `backend/src/services/task_service.py`. (Ref: `spec.md` - User Story 2, `data-model.md`)
- [x] T026 [P] [US2] Implement task deletion service logic in `backend/src/services/task_service.py`. (Ref: `spec.md` - User Story 2, `data-model.md`)
- [x] T027 [P] [US2] Implement task ownership enforcement logic within task services. (Ref: `spec.md` - FR-005)
- [x] T028 [P] [US2] Create FastAPI endpoints for task creation (`POST /api/tasks`) in `backend/src/api/v1/endpoints/tasks.py`. (Ref: `spec.md` - FR-API-004, `openapi.yaml`)
- [x] T029 [P] [US2] Create FastAPI endpoints for listing tasks (`GET /api/tasks`) in `backend/src/api/v1/endpoints/tasks.py`. (Ref: `spec.md` - FR-API-004, `openapi.yaml`)
- [x] T030 [P] [US2] Create FastAPI endpoints for retrieving a single task (`GET /api/tasks/{task_id}`) in `backend/src/api/v1/endpoints/tasks.py`. (Ref: `spec.md` - FR-API-004, `openapi.yaml`)
- [x] T031 [P] [US2] Create FastAPI endpoints for updating a task (`PUT /api/tasks/{task_id}`) in `backend/src/api/v1/endpoints/tasks.py`. (Ref: `spec.md` - FR-API-004, `openapi.yaml`)
- [x] T032 [P] [US2] Create FastAPI endpoints for deleting a task (`DELETE /api/tasks/{task_id}`) in `backend/src/api/v1/endpoints/tasks.py`. (Ref: `spec.md` - FR-API-004, `openapi.yaml`)
- [x] T033 [P] [US2] Implement API client functions for task CRUD operations in `frontend/src/lib/api.ts`.
- [x] T034 [P] [US2] Create Frontend Dashboard page (`frontend/src/app/dashboard/page.tsx`). (Ref: `spec.md` - UI Pages)
- [x] T035 [P] [US2] Implement Task List component (`frontend/src/components/task-list.tsx`). (Ref: `spec.md` - UI Components)
- [x] T036 [P] [US2] Implement Task Form component (`frontend/src/components/task-form.tsx`). (Ref: `spec.md` - UI Components)
- [x] T037 [P] [US2] Implement task state management and data fetching in `frontend/src/hooks/use-tasks.ts`.

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T038 Implement logging and tracing for backend services.
- [x] T039 Implement comprehensive input validation for all backend API endpoints. (Ref: `spec.md` - FR-006)
- [x] T040 Implement custom error handlers for specific HTTP exceptions in backend. (Ref: `spec.md` - FR-API-006)
- [x] T041 Ensure all UI components and pages adhere to responsive design principles using Tailwind CSS. (Ref: `spec.md` - UI Responsive Layout Requirements)
- [x] T042 Implement unit and integration tests for backend services and API endpoints. (Ref: `plan.md` - Testing)
- [x] T043 Implement unit and integration/E2E tests for frontend components and pages. (Ref: `plan.md` - Testing)
- [x] T044 Finalize `requirements.txt` for backend and `package.json` for frontend with exact dependencies.

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Can start after Foundational (Phase 2) - May integrate with US1 but should be independently testable

### Within Each User Story

- Models before services
- Services before endpoints
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- All tasks within a user story marked [P] can run in parallel

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1
   - Developer B: User Story 2
3. Stories complete and integrate independently

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
