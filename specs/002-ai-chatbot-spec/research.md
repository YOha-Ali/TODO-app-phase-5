# Research: AI Chatbot Assistant

**Date**: 2026-01-25
**Status**: Final
**Input**: `plan.md` Technical Context

## 1. AI Model Selection

-   **Decision**: Use the `gemini-2.5-flash` model from the Google GenAI SDK.
-   **Rationale**: This model was chosen for its balance of speed and capability. It is well-suited for conversational AI and supports the "function calling" (tools) feature, which is essential for allowing the AI to interact with the application's task list.
-   **Alternatives Considered**:
    -   Larger models (e.g., Gemini Pro): Considered more powerful but potentially slower and more expensive for this real-time chat application.
    -   Other AI providers: Google GenAI was selected due to familiarity and ease of integration with the Python backend.

## 2. Conversation State Management

-   **Decision**: Implement a stateless chat design. Each user message is treated as a new, independent request.
-   **Rationale**: A stateless approach significantly simplifies the architecture. It eliminates the need for a conversation history database, which in turn avoids complexities around data storage, and user privacy. For the purpose of a simple task-management assistant, long-term memory was deemed unnecessary.
-   **Alternatives Considered**:
    -   **Session-based history**: Storing the conversation history in memory for the duration of a user's session. This would allow for multi-turn conversations but would increase memory usage and complexity.
    -   **Persistent history**: Storing all conversations in a database. This would provide a full chat history but would require significant work around data modeling, storage, and user privacy, which was out of scope.

## 3. Backend Integration

-   **Decision**: Expose the chatbot as a single `POST /chat` endpoint directly in the main FastAPI application.
-   **Rationale**: Given the simplicity of the feature (one primary action), a single endpoint is sufficient. Integrating it directly into `main.py` was the quickest approach for this hackathon-style project, avoiding the need for additional routers or service layers.
-   **Alternatives Considered**:
    -   **Dedicated Chat Service**: Creating a separate service/module for the chat logic. This would be a cleaner approach for a larger application but was deemed over-engineering for the current scope.
    -   **WebSocket Integration**: Using WebSockets for a persistent, bi-directional connection. This would be more efficient for a high-traffic chat application but adds complexity to both the frontend and backend, which was not justified for this feature.
