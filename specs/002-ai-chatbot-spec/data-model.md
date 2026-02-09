# Data Model: AI Chatbot Assistant

**Date**: 2026-01-25
**Status**: Final
**Input**: `spec.md` Key Entities

This document describes the data entities relevant to the AI Chatbot feature. The data is managed in-memory by the backend and is not persistent.

## 1. Task Entity

Represents a single task or "bounty" on the bounty board.

-   **Entity Name**: `Task`
-   **Description**: A single item on the todo list.
-   **Storage**: Part of an in-memory Python list (`tasks_db`).

### Attributes

| Attribute | Data Type | Description                      | Constraints      |
| --------- | --------- | -------------------------------- | ---------------- |
| `id`      | Integer   | The unique identifier for the task. | Primary Key, Auto-incrementing |
| `title`   | String    | The description of the task.     | Required, Non-empty |
| `status`  | String    | The current status of the task.  | e.g., "Open", "Completed" |

### State Transitions

The `status` attribute can be changed via the `update_task_status` tool available to the AI.
- A `Task` is created with a default status of "Open".
- The status can be updated to any string value provided by the user through the chatbot.

### Relationships

-   A `Task` has no direct relationships with other entities. It is a self-contained object within the `tasks_db` list.
