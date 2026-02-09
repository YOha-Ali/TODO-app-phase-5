# Tasks: AI Chatbot Assistant

**Input**: Design documents from `specs/002-ai-chatbot-spec/`
**Prerequisites**: `plan.md`, `spec.md`

**Note**: This is a retrospective task list for documentation purposes.

## Phase 1: Backend Implementation (User Story 1 & 2)

**Goal**: Create the backend endpoint that powers the AI chatbot, including the AI model integration and function-calling tools.
**Independent Test**: The endpoint can be tested independently using an API client like `curl` or Postman by sending a JSON payload with a prompt and verifying the response.

### Implementation for User Story 1 & 2

- [x] T001 [P] [US1] Add `google-generativeai` to `backend/requirements.txt`.
- [x] T002 [US1] Define the Pydantic `Query` model for the incoming request body in `backend/main.py`.
- [x] T003 [US1] Initialize the GenAI client with the API key and system instruction in `backend/main.py`.
- [x] T004 [P] [US1] Implement the `list_tasks` tool function to read from the in-memory `tasks_db` in `backend/main.py`.
- [x] T005 [P] [US1] Implement the `add_task` tool function to add a new task to `tasks_db` in `backend/main.py`.
- [x] T006 [P] [US1] Implement the `update_task_status` tool function to modify a task in `tasks_db` in `backend/main.py`.
- [x] T007 [P] [US1] Implement the `delete_task_by_id` tool function to remove a task from `tasks_db` in `backend/main.py`.
- [x] T008 [US1] Create the `POST /chat` endpoint using FastAPI in `backend/main.py`.
- [x] T009 [US1] In the `/chat` endpoint, call the `client.models.generate_content` method, passing the user prompt and the defined tool functions in `backend/main.py`.
- [x] T010 [US1] Implement the response logic to return the AI's text and the updated `tasks_db` in `backend/main.py`.
- [x] T011 [P] [US1] Add basic error handling to the `/chat` endpoint in `backend/main.py`.

---

## Phase 2: Frontend Implementation (User Story 1 & 2)

**Goal**: Build the user-facing chat interface and connect it to the backend endpoint.
**Independent Test**: The frontend can be tested by running the application, opening the chat window, and interacting with it. The backend endpoint can be mocked to return sample responses.

### Implementation for User Story 1 & 2

- [x] T012 [P] [US1] Add `lucide-react` icons for the chat trigger button to `frontend/package.json`.
- [x] T013 [US1] Add state variables for chat visibility (`isChatOpen`) and user input (`chatInput`) in `frontend/src/app/dashboard/page.tsx`.
- [x] T014 [US1] Implement the floating chat trigger button and its open/close toggle logic in `frontend/src/app/dashboard/page.tsx`.
- [x] T015 [P] [US1] Add CSS styles for the chat box, message display, and input row within the `style` tag in `frontend/src/app/dashboard/page.tsx`.
- [x] T016 [US1] Build the JSX structure for the AI chat box, including the header, message display area, and input form in `frontend/src/app/dashboard/page.tsx`.
- [x] T017 [US1] Implement the `handleAIChat` async function to send a `fetch` request to the `POST /chat` backend endpoint in `frontend/src/app/dashboard/page.tsx`.
- [x] T018 [US1] Add logic within `handleAIChat` to update the component's state with the user's message and the AI's response in `frontend/src/app/dashboard/page.tsx`.
- [x] T019 [US1] Ensure the main task list on the dashboard is re-rendered using the `tasks` array returned from the `/chat` API response in `frontend/src/app/dashboard/page.tsx`.
- [x] T020 [P] [US1] Add a `useRef` to automatically scroll the chat display to the latest message in `frontend/src/app/dashboard/page.tsx`.

---

## Phase 3: Polish & Cross-Cutting Concerns

**Purpose**: Final touches and documentation.

- [x] T021 [P] Add comments to the code in `backend/main.py` and `frontend/src/app/dashboard/page.tsx` to explain key sections.
- [x] T022 Run `quickstart.md` validation to ensure the feature is working as documented.

---

## Dependencies & Execution Order

-   **Phase 1 (Backend)** can be completed independently of the frontend.
-   **Phase 2 (Frontend)** depends on the completion of Phase 1, as it needs the `/chat` endpoint to be available.
-   Within each phase, tasks marked with `[P]` can be worked on in parallel.

## Implementation Strategy

### Incremental Delivery

1.  **Backend First**: Complete all Phase 1 tasks to have a functional API endpoint. This can be tested via an API client.
2.  **Frontend Integration**: Complete Phase 2 tasks to build the UI and connect it to the now-functional backend. This delivers the complete, user-facing feature.
